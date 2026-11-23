"""IPDA dealing-range lens for candidate internal/external liquidity."""
from __future__ import annotations
import pandas as pd


def classify_range_liquidity(levels: pd.DataFrame, *, dealing_range_low: float,
                             dealing_range_high: float, range_id: str,
                             range_available_at: str, as_of: str) -> pd.DataFrame:
    """Classify known levels relative to a point-in-time dealing range.

    This is an IPDA methodology lens, not proof of institutional intent or a
    standalone signal. Internal = within range; external above = BSL,
    external below = SSL. Future information is excluded.
    """
    if dealing_range_low >= dealing_range_high:
        raise ValueError("dealing_range_low must be below dealing_range_high")
    required = {"level_id", "price", "available_at"}
    if missing := sorted(required.difference(levels.columns)):
        raise ValueError(f"Missing liquidity level columns: {', '.join(sorted(missing))}")
    available = pd.to_datetime(range_available_at, utc=True)
    cutoff = pd.to_datetime(as_of, utc=True)
    columns = [*levels.columns, "range_id", "range_low", "range_high",
               "range_class", "range_classification", "liquidity_side",
               "methodology", "classification_available_at"]
    if available > cutoff:
        return pd.DataFrame(columns=columns)
    data = levels.copy()
    data["available_at"] = pd.to_datetime(data["available_at"], utc=True, errors="coerce")
    data["price"] = pd.to_numeric(data["price"], errors="coerce")
    data = data.loc[data["available_at"].notna() & data["price"].notna()
                    & (data["available_at"] <= cutoff)].copy()
    classes = []
    for price in data["price"]:
        if dealing_range_low <= float(price) <= dealing_range_high:
            classes.append(("IRL", "INTERNAL_RANGE_LIQUIDITY", "INTERNAL"))
        elif float(price) > dealing_range_high:
            classes.append(("ERL", "EXTERNAL_RANGE_LIQUIDITY", "BSL"))
        else:
            classes.append(("ERL", "EXTERNAL_RANGE_LIQUIDITY", "SSL"))
    for col, idx in (("range_class", 0), ("range_classification", 1), ("liquidity_side", 2)):
        data[col] = [item[idx] for item in classes]
    data["range_id"] = range_id
    data["range_low"] = float(dealing_range_low)
    data["range_high"] = float(dealing_range_high)
    data["methodology"] = "IPDA_DEALING_RANGE_LENS"
    data["classification_available_at"] = available
    return data.reset_index(drop=True)

"""Versioned, deterministic Market State snapshot assembly."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path

import pandas as pd

MARKET_STATE_SCHEMA_VERSION = "0.14.0"
ANALYSIS_VERSION = "mie-0.8.0"


def build_market_state(
    bars: pd.DataFrame,
    features: pd.DataFrame,
    swings: pd.DataFrame,
    structure_events: pd.DataFrame,
    liquidity_levels: pd.DataFrame,
    *,
    reference_levels: pd.DataFrame | None = None,
    instrument: str,
    broker: str | None = None,
    as_of: str | None = None,
    regime_frame: pd.DataFrame | None = None,
    data_quality: str = "NOT_ASSESSED",
    missing_information: list[str] | None = None,
    liquidity_pools: pd.DataFrame | None = None,
    liquidity_state_events: pd.DataFrame | None = None,
    fvg_events: pd.DataFrame | None = None,
    fvg_interactions: pd.DataFrame | None = None,
    evidence_graph: dict | None = None,
    evidence_bundles: list[dict] | None = None,
    scenarios: list[dict] | None = None,
    multi_timeframe_context: dict | None = None,
    methodology_assessments: list[dict] | None = None,
    vwap_references: pd.DataFrame | None = None,
    bar_volume_profile: pd.DataFrame | None = None,
    bar_range_tpo: pd.DataFrame | None = None,
    initial_balance: pd.DataFrame | None = None,
    initial_balance_extensions: pd.DataFrame | None = None,
    auction_context: dict | None = None,
) -> dict:
    if bars.empty:
        raise ValueError("Cannot build Market State without bars")
    required = {"time", "open", "high", "low", "close"}
    if missing := sorted(required.difference(bars.columns)):
        raise ValueError(f"Missing Market State bar columns: {', '.join(missing)}")

    data = bars.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True)
    data = data.sort_values("time").reset_index(drop=True)
    if as_of:
        clock = pd.Timestamp(as_of)
        clock = clock.tz_localize("UTC") if clock.tzinfo is None else clock.tz_convert("UTC")
    else:
        # The latest observed open proves the preceding bar's close, not its own.
        clock = data["time"].iloc[-1]

    data["available_at"] = data["time"].shift(-1)
    known_bars = data.loc[
        data["available_at"].notna() & (data["available_at"] <= clock)
    ]
    latest = known_bars.iloc[-1] if not known_bars.empty else None
    as_of = clock.isoformat()
    observation_time = latest["time"] if latest is not None else None

    if multi_timeframe_context is not None:
        if not isinstance(multi_timeframe_context, dict):
            raise ValueError("Multi-timeframe context must be an object")
        if multi_timeframe_context.get("schema_version") != "0.3.0":
            raise ValueError("Market State requires multi-timeframe-context schema 0.3.0")
        if not isinstance(multi_timeframe_context.get("as_of"), str):
            raise ValueError("Multi-timeframe context requires an ISO as_of timestamp")
        mtf_as_of = pd.Timestamp(multi_timeframe_context.get("as_of"))
        mtf_as_of = mtf_as_of.tz_localize("UTC") if mtf_as_of.tzinfo is None else mtf_as_of.tz_convert("UTC")
        if mtf_as_of > clock:
            raise ValueError("Multi-timeframe context is newer than Market State as_of")

    for assessment in methodology_assessments or []:
        if not isinstance(assessment, dict):
            raise ValueError("Methodology assessments must be objects")
        if str(assessment.get("instrument", "")).upper() != instrument.upper():
            raise ValueError("Methodology assessment instrument does not match Market State")
        if not isinstance(assessment.get("as_of"), str):
            raise ValueError("Methodology assessment requires an ISO as_of timestamp")
        assessment_as_of = pd.Timestamp(assessment.get("as_of"))
        assessment_as_of = (
            assessment_as_of.tz_localize("UTC")
            if assessment_as_of.tzinfo is None else assessment_as_of.tz_convert("UTC")
        )
        if assessment_as_of > clock:
            raise ValueError("Methodology assessment is newer than Market State as_of")

    def records(frame: pd.DataFrame, time_column: str, limit: int = 20) -> list[dict]:
        if frame.empty or time_column not in frame.columns:
            return []
        selected = frame.copy()
        selected[time_column] = pd.to_datetime(selected[time_column], utc=True, errors="coerce")
        selected = selected.loc[selected[time_column] <= pd.Timestamp(as_of)]
        selected = selected.sort_values(time_column).tail(limit)
        clean = selected.astype(object).where(pd.notna(selected), None)
        return json.loads(clean.to_json(orient="records", date_format="iso"))

    available_vwap = vwap_references.copy() if vwap_references is not None else pd.DataFrame()
    if not available_vwap.empty:
        if "available_at" not in available_vwap.columns:
            raise ValueError("VWAP references require available_at")
        available_vwap["available_at"] = pd.to_datetime(
            available_vwap["available_at"], utc=True, errors="coerce"
        )
        if available_vwap["available_at"].isna().any():
            raise ValueError("VWAP references contain invalid available_at")
        available_vwap = available_vwap.loc[
            available_vwap["available_at"] <= pd.Timestamp(as_of)
        ]

    available_profile = bar_volume_profile.copy() if bar_volume_profile is not None else pd.DataFrame()
    if not available_profile.empty:
        if "available_at" not in available_profile.columns:
            raise ValueError("Bar profile bins require available_at")
        available_profile["available_at"] = pd.to_datetime(available_profile["available_at"], utc=True, errors="coerce")
        if available_profile["available_at"].isna().any():
            raise ValueError("Bar profile bins contain invalid available_at")
        available_profile = available_profile.loc[available_profile["available_at"] <= pd.Timestamp(as_of)]

    available_tpo = bar_range_tpo.copy() if bar_range_tpo is not None else pd.DataFrame()
    if not available_tpo.empty:
        if "available_at" not in available_tpo.columns:
            raise ValueError("TPO profile bins require available_at")
        available_tpo["available_at"] = pd.to_datetime(available_tpo["available_at"], utc=True, errors="coerce")
        if available_tpo["available_at"].isna().any():
            raise ValueError("TPO profile bins contain invalid available_at")
        available_tpo = available_tpo.loc[available_tpo["available_at"] <= pd.Timestamp(as_of)]

    available_initial_balance = initial_balance.copy() if initial_balance is not None else pd.DataFrame()
    if not available_initial_balance.empty:
        if "available_at" not in available_initial_balance.columns:
            raise ValueError("Initial Balance rows require available_at")
        available_initial_balance["available_at"] = pd.to_datetime(available_initial_balance["available_at"], utc=True, errors="coerce")
        if available_initial_balance["available_at"].isna().any():
            raise ValueError("Initial Balance rows contain invalid available_at")
        available_initial_balance = available_initial_balance.loc[available_initial_balance["available_at"] <= pd.Timestamp(as_of)]

    available_initial_balance_extensions = initial_balance_extensions.copy() if initial_balance_extensions is not None else pd.DataFrame()
    if not available_initial_balance_extensions.empty:
        if "available_at" not in available_initial_balance_extensions.columns:
            raise ValueError("Initial Balance extension rows require available_at")
        available_initial_balance_extensions["available_at"] = pd.to_datetime(
            available_initial_balance_extensions["available_at"], utc=True, errors="coerce"
        )
        if available_initial_balance_extensions["available_at"].isna().any():
            raise ValueError("Initial Balance extensions contain invalid available_at")
        available_initial_balance_extensions = available_initial_balance_extensions.loc[
            available_initial_balance_extensions["available_at"] <= pd.Timestamp(as_of)
        ]

    available_levels = liquidity_levels.copy()
    if not available_levels.empty:
        available_levels["available_at"] = pd.to_datetime(
            available_levels["available_at"], utc=True, errors="coerce"
        )
        available_levels = available_levels.loc[
            available_levels["available_at"] <= pd.Timestamp(as_of)
        ]

    latest_features = {}
    if not features.empty:
        feature_data = features.copy()
        if "time" in feature_data.columns:
            feature_data["time"] = pd.to_datetime(feature_data["time"], utc=True)
            if observation_time is None:
                feature_data = feature_data.iloc[0:0]
            else:
                feature_data = feature_data.loc[feature_data["time"] <= observation_time]
        else:
            feature_data = feature_data.iloc[0:0]
        if not feature_data.empty:
            row = feature_data.iloc[-1]
            for key in ("true_range", "candle_range", "body_size"):
                if key in feature_data.columns and pd.notna(row[key]):
                    latest_features[key] = float(row[key])
            for key in feature_data.columns:
                if key.startswith(("atr_", "realized_volatility_")) and pd.notna(row[key]):
                    latest_features[key] = float(row[key])

    regime_label, volatility_state = "UNKNOWN", "UNKNOWN"
    if regime_frame is not None and not regime_frame.empty:
        regime_data = regime_frame.copy()
        regime_data["time"] = pd.to_datetime(regime_data["time"], utc=True)
        if observation_time is None:
            regime_data = regime_data.iloc[0:0]
        else:
            regime_data = regime_data.loc[regime_data["time"] <= observation_time]
        if not regime_data.empty:
            regime_row = regime_data.iloc[-1]
            regime_label = str(regime_row.get("regime", "UNKNOWN"))
            ratio = regime_row.get("volatility_ratio")
            if pd.notna(ratio):
                volatility_state = (
                    "EXPANDING" if float(ratio) >= 1.5 else
                    "CONTRACTING" if float(ratio) <= 0.7 else "NORMAL"
                )

    direction = "UNKNOWN"
    direction_status = "INSUFFICIENT_DATA" if latest is None else "NO_DIRECTIONAL_EVIDENCE"
    direction_evidence = None
    if latest is not None and not structure_events.empty:
        if {"event_time", "resulting_trend"}.issubset(structure_events.columns):
            directional_events = structure_events.copy()
            directional_events["event_time"] = pd.to_datetime(
                directional_events["event_time"], utc=True, errors="coerce"
            )
            directional_events = directional_events.loc[
                directional_events["event_time"].notna()
                & (directional_events["event_time"] <= clock)
                & directional_events["resulting_trend"].isin(["BULLISH", "BEARISH"])
            ]
            if not directional_events.empty:
                latest_event_time = directional_events["event_time"].max()
                latest_events = directional_events.loc[
                    directional_events["event_time"] == latest_event_time
                ]
                latest_directions = set(latest_events["resulting_trend"].astype(str))
                if len(latest_directions) > 1:
                    direction_status = "CONFLICTING_EVIDENCE"
                else:
                    direction = next(iter(latest_directions))
                    direction_status = "AVAILABLE"
                    selected = latest_events.iloc[-1]
                    direction_evidence = {
                        "event_time": selected["event_time"].isoformat(),
                        "structure_event": (
                            str(selected["structure_event"])
                            if pd.notna(selected.get("structure_event")) else None
                        ),
                        "resulting_trend": direction,
                    }

    return {
        "schema_version": MARKET_STATE_SCHEMA_VERSION,
        "analysis_version": ANALYSIS_VERSION,
        "instrument": instrument,
        "broker": broker,
        "as_of": as_of,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "data_quality": data_quality,
        "market_state": {
            "regime": regime_label,
            "direction": direction,
            "direction_status": direction_status,
            "direction_evidence": direction_evidence,
            "volatility_state": volatility_state,
            "session": "UNKNOWN",
        },
        "observations": {
            "status": "AVAILABLE" if latest is not None else "INSUFFICIENT_DATA",
            "latest_ohlc": ({
                "time": latest["time"].isoformat(),
                "available_at": latest["available_at"].isoformat(),
                "open": float(latest["open"]), "high": float(latest["high"]),
                "low": float(latest["low"]), "close": float(latest["close"]),
            } if latest is not None else None),
            "quantitative_features": latest_features,
        },
        "structural_events": records(structure_events, "event_time"),
        "swing_points": records(swings, "confirmed_at"),
        "liquidity_levels": records(available_levels, "available_at"),
        "reference_levels": records(
            reference_levels if reference_levels is not None else liquidity_levels,
            "available_at",
        ),
        "liquidity_pools": records(
            liquidity_pools if liquidity_pools is not None else pd.DataFrame(),
            "available_at",
        ),
        "liquidity_state_events": records(
            liquidity_state_events if liquidity_state_events is not None else pd.DataFrame(),
            "event_time",
        ),
        "fair_value_gaps": records(
            fvg_events if fvg_events is not None else pd.DataFrame(),
            "available_at",
        ),
        "fvg_interactions": records(
            fvg_interactions if fvg_interactions is not None else pd.DataFrame(),
            "available_at",
        ),
        "evidence_bundles": list(evidence_bundles or []),
        "multi_timeframe_context": multi_timeframe_context,
        "methodology_assessments": list(methodology_assessments or []),
        "vwap_references": records(available_vwap, "available_at"),
        "bar_volume_profile": records(available_profile, "available_at", limit=200),
        "bar_range_tpo": records(available_tpo, "available_at", limit=200),
        "initial_balance": records(available_initial_balance, "available_at", limit=50),\n        "initial_balance_extensions": records(available_initial_balance_extensions, "available_at", limit=200),
        "auction_context": auction_context or {"schema_version": "auction-context/0.1.0", "status": "NOT_CONFIGURED", "profiles": [], "value_migration": []},
        "evidence_graph": evidence_graph or {
            "schema_version": "evidence-graph/0.6.0", "node_count": 0,
            "edge_count": 0, "nodes": [], "edges": [],
        },
        "interpretations": [],
        "scenarios": list(scenarios or []),
        "uncertainties": [
            "Regime labels are heuristic and not statistically calibrated.",
            (
                "Direction is the latest causal structural trend on the supplied timeframe; it is not a trade signal."
                if multi_timeframe_context is None else
                "The single-timeframe direction and multi-timeframe context are separate views; neither is a trade signal."
            ),
            "Session classification is not implemented yet.",
            *(
                ["VWAP volume semantics are feed-specific and have not been independently verified."]
                if not available_vwap.empty
                and "volume_semantics_status" in available_vwap.columns
                and available_vwap["volume_semantics_status"].eq(
                    "DECLARED_NOT_INDEPENDENTLY_VERIFIED"
                ).any()
                else []
            ),
            *(
                ["Bar profile is a single-price-per-bar proxy; it is not trade-level Volume-at-Price or TPO/Market Profile."]
                if not available_profile.empty
                else []
            ),
            *(
                ["Bar profile volume semantics are feed-specific and have not been independently verified."]
                if not available_profile.empty
                and available_profile.get("volume_semantics_status", pd.Series(dtype=object)).eq("DECLARED_NOT_INDEPENDENTLY_VERIFIED").any()
                else []
            ),
            *(
                ["TPO is a bar-range proxy: OHLC high/low is assigned to time brackets and does not reveal the exact traded-price path."]
                if not available_tpo.empty
                else []
            ),
            *(
                ["TPO bar-range proxy is not exchange-grade Market Profile; validate against trade-level data before interpreting value."]
                if not available_tpo.empty
                else []
            ),
            *(
                ["Initial Balance is developing or has insufficient bar coverage; do not treat its levels as complete."]
                if not available_initial_balance.empty
                and available_initial_balance.get("status", pd.Series(dtype=object)).ne("COMPLETE").any()
                else []
            ),
            *(\n                ["Initial Balance extensions are descriptive OHLC range reach measurements, not acceptance/rejection or trade signals."]\n                if not available_initial_balance_extensions.empty\n                else []\n            ),\n            *(\n                ["Initial Balance levels are descriptive session range references; they do not prove acceptance or rejection."]
                if not available_initial_balance.empty
                else []
            ),
            *(
                ["Multi-timeframe structure is conflicting; no consensus direction is selected."]
                if multi_timeframe_context is not None
                and multi_timeframe_context.get("alignment") == "CONFLICTING_TIMEFRAME_EVIDENCE"
                else []
            ),
            *(
                ["Multi-timeframe evidence is partial or insufficient."]
                if multi_timeframe_context is not None
                and multi_timeframe_context.get("alignment") in {
                    "PARTIAL_DIRECTIONAL_EVIDENCE", "INSUFFICIENT_DIRECTIONAL_EVIDENCE"
                }
                else []
            ),
            *(
                ["Conflicting structural directions share the latest event timestamp."]
                if direction_status == "CONFLICTING_EVIDENCE" else []
            ),
        ],
        "missing_information": (
            list(missing_information or []) +
            (["No completed OHLC bar is provably available at as_of."] if latest is None else [])
        ),
    }


def write_market_state(snapshot: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )
    temporary.replace(path)

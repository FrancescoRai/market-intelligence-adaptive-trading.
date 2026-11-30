"""Deterministic, causal quantitative market features.
Candle-derived features are available at the next observed bar timestamp.
"""
from __future__ import annotations
import math
import pandas as pd

FEATURE_VERSION = "quant-features/0.4.0"

def compute_quantitative_features(frame: pd.DataFrame, *, swing_left: int = 2, swing_right: int = 2, atr_period: int = 14, volatility_period: int = 20) -> tuple[pd.DataFrame, pd.DataFrame]:
    required = {"time", "open", "high", "low", "close"}
    missing = sorted(required.difference(frame.columns))
    if missing: raise ValueError(f"Missing feature input columns: {', '.join(missing)}")
    if min(swing_left, swing_right, atr_period, volatility_period) < 1: raise ValueError("Feature periods and swing windows must be positive")
    data = frame.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    if data["time"].isna().any(): raise ValueError("Invalid timestamps in feature input")
    data = data.sort_values("time").reset_index(drop=True)
    if data["time"].duplicated().any(): raise ValueError("Duplicate timestamps in feature input")
    for column in ("open", "high", "low", "close"):
        data[column] = pd.to_numeric(data[column], errors="coerce")
        if data[column].isna().any(): raise ValueError(f"Non-numeric values in {column}")
        if not data[column].map(math.isfinite).all(): raise ValueError(f"Non-finite values in {column}")
    if (data[["open", "high", "low", "close"]] <= 0).any().any(): raise ValueError("OHLC prices must be positive")
    invalid = ((data["high"] < data["low"]) | (data["high"] < data["open"]) | (data["high"] < data["close"]) | (data["low"] > data["open"]) | (data["low"] > data["close"]))
    if invalid.any(): raise ValueError("Inconsistent OHLC values (high below low or open/close outside range)")
    previous_close = data["close"].shift(1)
    data["true_range"] = pd.concat([data["high"]-data["low"], (data["high"]-previous_close).abs(), (data["low"]-previous_close).abs()], axis=1).max(axis=1)
    data[f"atr_{atr_period}"] = data["true_range"].rolling(atr_period, min_periods=atr_period).mean()
    data[f"atr_percent_{atr_period}"] = data[f"atr_{atr_period}"].div(data["close"].where(data["close"]>0))*100
    # Directional movement / ADX-style trend strength, causal rolling computation.
    up_move=data["high"].diff()
    down_move=-data["low"].diff()
    plus_dm=up_move.where((up_move>down_move)&(up_move>0),0.0)
    minus_dm=down_move.where((down_move>up_move)&(down_move>0),0.0)
    smooth_tr=data["true_range"].rolling(atr_period,min_periods=atr_period).sum()
    plus_di=100*plus_dm.rolling(atr_period,min_periods=atr_period).sum().div(smooth_tr.where(smooth_tr>0))
    minus_di=100*minus_dm.rolling(atr_period,min_periods=atr_period).sum().div(smooth_tr.where(smooth_tr>0))
    dx=100*(plus_di-minus_di).abs().div((plus_di+minus_di).where((plus_di+minus_di)>0))
    data[f"plus_di_{atr_period}"]=plus_di
    data[f"minus_di_{atr_period}"]=minus_di
    data[f"adx_{atr_period}"]=dx.rolling(atr_period,min_periods=atr_period).mean()

    log_returns = data["close"].map(math.log).diff()
    data["log_return_1"] = log_returns
    data["return_1"] = data["close"].pct_change()
    for period in (5,10,20):
        data[f"return_{period}"] = data["close"].pct_change(period)
    # Previous-window channel avoids using the current candle in breakout reference.
    for period in (20,50):
        data[f"donchian_high_{period}"] = data["high"].shift(1).rolling(period,min_periods=period).max()
        data[f"donchian_low_{period}"] = data["low"].shift(1).rolling(period,min_periods=period).min()
        data[f"donchian_mid_{period}"] = (data[f"donchian_high_{period}"]+data[f"donchian_low_{period}"])/2
        data[f"distance_to_donchian_high_{period}"] = data["close"].div(data[f"donchian_high_{period}"].where(data[f"donchian_high_{period}"]>0))-1
        data[f"distance_to_donchian_low_{period}"] = data["close"].div(data[f"donchian_low_{period}"].where(data[f"donchian_low_{period}"]>0))-1

    # Trend/momentum and volatility measures: descriptive features, not trade signals.
    for period in (9, 20, 50):
        data[f"ema_{period}"] = data["close"].ewm(span=period, adjust=False, min_periods=period).mean()
        data[f"close_vs_ema_{period}"] = data["close"].div(data[f"ema_{period}"].where(data[f"ema_{period}"]>0))-1
    delta = data["close"].diff()
    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)
    avg_gain = gains.ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    avg_loss = losses.ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    rs = avg_gain.div(avg_loss.where(avg_loss>0))
    data["rsi_14"] = 100 - (100/(1+rs))
    data.loc[(avg_gain>0)&(avg_loss==0), "rsi_14"] = 100.0
    data.loc[(avg_gain==0)&(avg_loss>0), "rsi_14"] = 0.0
    data.loc[(avg_gain==0)&(avg_loss==0), "rsi_14"] = 50.0
    ema_fast = data["close"].ewm(span=12, adjust=False, min_periods=12).mean()
    ema_slow = data["close"].ewm(span=26, adjust=False, min_periods=26).mean()
    data["macd_12_26"] = ema_fast-ema_slow
    data["macd_signal_9"] = data["macd_12_26"].ewm(span=9, adjust=False, min_periods=9).mean()
    data["macd_histogram"] = data["macd_12_26"]-data["macd_signal_9"]
    bb_mid = data["close"].rolling(20, min_periods=20).mean()
    bb_std = data["close"].rolling(20, min_periods=20).std()
    data["bollinger_mid_20"] = bb_mid
    data["bollinger_upper_20_2"] = bb_mid+2*bb_std
    data["bollinger_lower_20_2"] = bb_mid-2*bb_std
    data["bollinger_width_20"] = (4*bb_std).div(bb_mid.where(bb_mid>0))
    data["bollinger_percent_b_20"] = (data["close"]-(bb_mid-2*bb_std)).div((4*bb_std).where((4*bb_std)>0))
    data["close_zscore_20"] = (data["close"]-bb_mid).div(bb_std.where(bb_std>0))
    data[f"realized_volatility_{volatility_period}"] = log_returns.rolling(volatility_period, min_periods=volatility_period).std()
    data["candle_range"] = data["high"]-data["low"]
    data["body_size"] = (data["close"]-data["open"]).abs()
    data["body_to_range"] = data["body_size"].div(data["candle_range"].where(data["candle_range"]>0))
    data["upper_wick"] = data["high"]-data[["open","close"]].max(axis=1)
    data["lower_wick"] = data[["open","close"]].min(axis=1)-data["low"]
    data["close_location_in_range"] = (data["close"]-data["low"]).div(data["candle_range"].where(data["candle_range"]>0))
    data["gap_from_previous_close"] = data["open"]-previous_close
    data["gap_pct_from_previous_close"] = data["open"].div(previous_close)-1
    data["atr_normalized_range"] = data["candle_range"].div(data[f"atr_{atr_period}"].where(data[f"atr_{atr_period}"]>0))
    net_move = (data["close"]-data["close"].shift(volatility_period)).abs()
    path_length = data["close"].diff().abs().rolling(volatility_period, min_periods=volatility_period).sum()
    data[f"directional_efficiency_{volatility_period}"] = net_move.div(path_length.where(path_length>0)).clip(0,1)
    if "volume" in data.columns:
        data["volume"] = pd.to_numeric(data["volume"], errors="coerce")
        if data["volume"].notna().any():
            vol=data["volume"].dropna()
            if (vol<0).any() or not vol.map(math.isfinite).all(): raise ValueError("Volume must be finite and non-negative")
            data[f"volume_sma_{volatility_period}"] = data["volume"].rolling(volatility_period, min_periods=volatility_period).mean()
            data[f"volume_zscore_{volatility_period}"] = (data["volume"]-data[f"volume_sma_{volatility_period}"]).div(data["volume"].rolling(volatility_period,min_periods=volatility_period).std().where(data["volume"].rolling(volatility_period,min_periods=volatility_period).std()>0))
            signed_volume = data["volume"] * data["close"].diff().map(lambda x: 1 if x>0 else -1 if x<0 else 0)
            data["obv"] = signed_volume.fillna(0).cumsum()
            typical_price = (data["high"]+data["low"]+data["close"])/3
            data["rolling_vwap_20"] = (typical_price*data["volume"]).rolling(20,min_periods=20).sum().div(data["volume"].rolling(20,min_periods=20).sum().where(data["volume"].rolling(20,min_periods=20).sum()>0))
            data["close_vs_rolling_vwap_20"] = data["close"].div(data["rolling_vwap_20"].where(data["rolling_vwap_20"]>0))-1
            data["volume_ratio"] = data["volume"].div(data[f"volume_sma_{volatility_period}"].where(data[f"volume_sma_{volatility_period}"]>0))
    data["feature_version"] = FEATURE_VERSION
    data["feature_available_at"] = data["time"].shift(-1)
    swings=[]
    for pivot in range(swing_left, len(data)-swing_right-1):
        left=data.iloc[pivot-swing_left:pivot]; right=data.iloc[pivot+1:pivot+swing_right+1]; current=data.iloc[pivot]
        available=data.iloc[pivot+swing_right+1]
        common={"pivot_time":current["time"],"confirmed_at":available["time"],"available_at":available["time"],"pivot_index":pivot,"confirmation_index":pivot+swing_right,"left_bars":swing_left,"right_bars":swing_right,"feature_version":FEATURE_VERSION}
        if current["high"]>left["high"].max() and current["high"]>right["high"].max(): swings.append({**common,"event_type":"SWING_HIGH","price":float(current["high"])})
        if current["low"]<left["low"].min() and current["low"]<right["low"].min(): swings.append({**common,"event_type":"SWING_LOW","price":float(current["low"])})
    columns=["pivot_time","confirmed_at","available_at","pivot_index","confirmation_index","left_bars","right_bars","event_type","price","feature_version"]
    return data,pd.DataFrame(swings,columns=columns)

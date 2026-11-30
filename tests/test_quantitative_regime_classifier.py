"""A425 classifier contracts; not executed."""
from market_intelligence.quantitative_regime_classifier import classify_quantitative_regime

def test_missing_inputs_fail_closed():
    r=classify_quantitative_regime({})
    assert r["status"]=="BLOCKED" and r["execution_authorized"] is False

def test_classifier_is_descriptive_only():
    r=classify_quantitative_regime({"close":100,"atr_14":2,"ema_20":101,"ema_50":102,"rsi_14":45,"directional_efficiency_20":0.4,"bollinger_width_20":0.04,"close_zscore_20":-1,"macd_histogram":-0.1,"close_vs_ema_20":-0.01,"close_vs_ema_50":-0.02})
    assert r["status"]=="CLASSIFIED"
    assert r["execution_authorized"] is False

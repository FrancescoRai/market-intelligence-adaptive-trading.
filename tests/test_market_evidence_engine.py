from market_intelligence.market_evidence_engine import evaluate_market_evidence


def context():
    return {
        "schema_version": "integrated-market-context/0.1.0",
        "instrument": "EURUSD",
        "as_of": "2026-11-27T12:00:00+00:00",
        "execution_authorized": False,
        "timeframes": {
            "H1": {"features": [{
                "time": "2026-11-27T10:00:00+00:00",
                "available_at": "2026-11-27T11:00:00+00:00",
                "close": 1.2, "regime": "TREND",
                "directional_efficiency": 0.8,
                "close_location_in_range": 0.9
            }], "confirmed_swings": []},
            "H4": {"features": [{
                "time": "2026-11-27T08:00:00+00:00",
                "available_at": "2026-11-27T12:00:00+00:00",
                "close": 1.1, "regime": "RANGE",
                "directional_efficiency": 0.15,
                "close_location_in_range": 0.4
            }], "confirmed_swings": []}
        }
    }


def test_engine_emits_bounded_score_and_no_execution():
    result = evaluate_market_evidence(context())
    assert -1 <= result["directional_evidence_score"] <= 1
    assert result["directional_bias"] in {"BULLISH", "BEARISH", "NEUTRAL"}
    assert result["execution_authorized"] is False
    assert result["order_submission_allowed"] is False
    assert result["timeframes_observed"] == 2


def test_future_available_feature_is_blocked():
    data = context()
    data["timeframes"]["H1"]["features"][0]["available_at"] = "2026-11-27T13:00:00+00:00"
    result = evaluate_market_evidence(data)
    assert "NO_CAUSAL_FEATURES:H1" in result["blockers"]


def test_cutoff_cannot_precede_context():
    import pytest
    with pytest.raises(ValueError):
        evaluate_market_evidence(context(), as_of="2026-11-27T10:00:00+00:00")

def test_engine_chooses_latest_causal_feature_not_array_last():
    data=context()
    data["timeframes"]["H1"]["features"]=[
      {"time":"2026-11-27T09:00:00Z","available_at":"2026-11-27T10:00:00Z","close":1.0,"regime":"TREND","directional_efficiency":0.8,"close_location_in_range":0.8},
      {"time":"2026-11-27T12:00:00Z","available_at":"2026-11-27T13:00:00Z","close":1.5,"regime":"TREND","directional_efficiency":0.9,"close_location_in_range":0.9}]
    result=evaluate_market_evidence(data,as_of="2026-11-27T12:00:00Z")
    row=next(x for x in result["timeframes"] if x["timeframe"]=="H1")
    assert row["status"]=="AVAILABLE"
    assert row["evidence"][0]["factor"]=="CLOSE_LOCATION"
    assert row["evidence"][0]["normalized"]==0.8


def test_short_momentum_uses_causal_features_only():
 data=context(); rows=[]
 for i,price in enumerate([1.0,1.01,1.02,1.03]):
  rows.append({"time":f"2026-11-27T0{i}:00:00Z","available_at":f"2026-11-27T0{i+1}:00:00Z","close":price,"regime":"RANGE","close_location_in_range":.5,"atr_14":.02})
 data["as_of"]="2026-11-27T05:00:00Z";data["timeframes"]={"H1":{"features":rows,"confirmed_swings":[]}}
 base=evaluate_market_evidence(data,as_of="2026-11-27T05:00:00Z")
 rows.append({"time":"2026-11-27T05:00:00Z","available_at":"2026-11-27T06:00:00Z","close":9.0,"regime":"TREND","directional_efficiency":1.0,"close_location_in_range":1.0,"atr_14":.02})
 future=evaluate_market_evidence(data,as_of="2026-11-27T05:00:00Z")
 assert base["timeframes"][0]["score"]==future["timeframes"][0]["score"]


def test_malformed_swing_timestamps_are_ignored():
 data=context();data["timeframes"]["H1"]["confirmed_swings"]=[{"event_type":"SWING_HIGH","price":1.2,"available_at":"bad timestamp"}]
 result=evaluate_market_evidence(data)
 assert result["timeframes"][0]["status"]=="AVAILABLE"


def test_quantitative_evidence_factors_contribute_and_are_exposed():
    data=context()
    row=data["timeframes"]["H1"]["features"][0]
    row.update({"close_vs_ema_20":0.01,"close_vs_ema_50":0.02,"rsi_14":65,
                "macd_histogram":0.0002,"atr_14":0.001,"close_zscore_20":1.2,
                "bollinger_width_20":0.02,"bollinger_percent_b_20":0.8,
                "close_vs_rolling_vwap_20":0.01,"volume_zscore_20":2.0,
                "volume_ratio":1.5,"obv":100})
    result=evaluate_market_evidence(data)
    factors={f["factor"] for tf in result["timeframes"] for f in tf["evidence"]}
    assert {"EMA_RELATIVE_POSITION","RSI_MOMENTUM","MACD_ATR_NORMALIZED",
            "PRICE_ZSCORE_CONTEXT","BOLLINGER_CONTEXT",
            "ROLLING_VWAP_RELATIVE_POSITION","VOLUME_ACTIVITY"}.issubset(factors)
    assert -1<=result["directional_evidence_score"]<=1


def test_cross_timeframe_conflict_resolver_is_included():
    data=context()
    data["timeframes"]["H1"]["features"][0]["close_vs_ema_20"]=0.01
    data["timeframes"]["H4"]["features"][0]["close_vs_ema_20"]=-0.01
    result=evaluate_market_evidence(data)
    conflict=result["source_balanced_conflict_resolution"]
    assert conflict["source_count"]==2
    assert conflict["state"] in {"CONFLICTING","WEAK_OR_MIXED","BULLISH_CONSENSUS","BEARISH_CONSENSUS"}
    assert conflict["execution_authorized"] is False


def test_market_evidence_excludes_bar_after_its_source_availability():
 context={"schema_version":"integrated-market-context/0.1.0","instrument":"EURUSD","as_of":"2026-11-28T12:00:00Z","timeframes":{"H1":{"features":[
  {"time":"2026-11-28T10:00:00Z","available_at":"2026-11-28T11:00:00Z","close":1.1,"regime":"TREND","directional_efficiency":0.9,"close_location_in_range":0.9},
  {"time":"2026-11-28T12:00:00Z","available_at":"2026-11-28T11:00:00Z","close":1.9,"regime":"TREND","directional_efficiency":0.9,"close_location_in_range":0.9},
 ]}}}
 result=evaluate_market_evidence(context,as_of="2026-11-28T12:00:00Z")
 row=next(x for x in result["timeframes"] if x["timeframe"]=="H1")
 assert row["reference_price"]==1.1
 assert row["reference_bar_time"]=="2026-11-28T10:00:00Z"
 assert row["available_at"]=="2026-11-28T11:00:00Z"


def test_market_evidence_excludes_swing_pivot_after_its_confirmation():
 data=context()
 data["timeframes"]["H1"]["confirmed_swings"]=[
  {"event_type":"SWING_HIGH","price":1.0,"pivot_time":"2026-11-27T09:00:00Z","available_at":"2026-11-27T10:00:00Z"},
  {"event_type":"SWING_HIGH","price":2.0,"pivot_time":"2026-11-27T11:30:00Z","available_at":"2026-11-27T11:00:00Z"},
 ]
 result=evaluate_market_evidence(data,as_of="2026-11-27T12:00:00Z")
 row=next(item for item in result["timeframes"] if item["timeframe"]=="H1")
 assert all(item.get("state")!="HIGHER_HIGH_HIGHER_LOW" for item in row["evidence"])

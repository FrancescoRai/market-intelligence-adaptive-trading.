from market_intelligence.decision_outcome_attribution import attribute_shadow_decisions

def test_decision_attribution_immature_and_mature():
    d=[{"decision_id":"d1","as_of":"2026-11-27T10:00:00Z","classification":"TRADE_CANDIDATE","direction":"BULLISH","timeframe":"H1","reference_price":100,"reference_bar_time":"2026-11-27T09:00:00Z","reference_available_at":"2026-11-27T10:00:00Z"}]
    bars={"H1":[{"time":"2026-11-27T11:00:00Z","close":101},{"time":"2026-11-27T12:00:00Z","close":99}]}
    r=attribute_shadow_decisions(d,bars_by_timeframe=bars,as_of="2026-11-27T12:00:00Z",horizons=(1,3))
    assert r["records"][0]["status"]=="MATURE" and r["records"][0]["alignment"] is True
    assert r["records"][1]["status"]=="IMMATURE"

def test_future_decisions_skipped():
    d=[{"decision_id":"future","as_of":"2026-11-27T13:00:00Z","timeframe":"H1","reference_price":100}]
    r=attribute_shadow_decisions(d,{},as_of="2026-11-27T12:00:00Z")
    assert r["skipped"][0]["reason"]=="DECISION_AFTER_CUTOFF"


def test_decision_time_from_memory_and_next_open_confirmation():
    d=[{"decision_id":"persisted","decision_at":"2026-11-27T10:00:00Z","decision_type":"TRADE_CANDIDATE","decision_source_classification":"TRADE_CANDIDATE","direction":"BULLISH","timeframe":"H1","reference_price":100,"reference_bar_time":"2026-11-27T09:00:00Z","reference_available_at":"2026-11-27T10:00:00Z","regime":"TREND","risk_assessment":{"status":"ASSESSED"}}]
    bars={"H1":[{"time":"2026-11-27T11:00:00Z","close":101},{"time":"2026-11-27T12:00:00Z","close":102}]}
    result=attribute_shadow_decisions(d,bars,as_of="2026-11-27T12:00:00Z",horizons=(1,))
    row=result["records"][0]
    assert row["status"]=="MATURE"
    assert row["observed_at"]=="2026-11-27T12:00:00+00:00"
    assert row["classification"]=="TRADE_CANDIDATE"
    assert row["market_classification"]=="TRADE_CANDIDATE"
    assert row["regime"]=="TREND"


def test_unclosed_post_decision_bar_is_not_counted():
    d=[{"decision_id":"intrabar","decision_at":"2026-11-27T11:30:00Z","decision_type":"TRADE_CANDIDATE","direction":"BULLISH","timeframe":"H1","reference_price":100,"reference_bar_time":"2026-11-27T10:30:00Z","reference_available_at":"2026-11-27T11:00:00Z"}]
    bars={"H1":[{"time":"2026-11-27T11:00:00Z","close":101},{"time":"2026-11-27T12:00:00Z","close":102},{"time":"2026-11-27T13:00:00Z","close":103}]}
    result=attribute_shadow_decisions(d,bars,as_of="2026-11-27T12:30:00Z",horizons=(1,))
    assert result["records"][0]["status"]=="IMMATURE"


def test_reference_must_be_available_at_decision_cutoff():
    d=[{"decision_id":"future-reference","decision_at":"2026-11-27T10:00:00Z","decision_type":"TRADE_CANDIDATE","direction":"BULLISH","timeframe":"H1","reference_price":100,"reference_available_at":"2026-11-27T11:00:00Z"}]
    result=attribute_shadow_decisions(d,{},as_of="2026-11-27T12:00:00Z")
    assert result["skipped"][0]["reason"]=="REFERENCE_NOT_AVAILABLE_AT_DECISION"


def test_missing_timeframe_bars_are_not_reported_as_immature():
    d=[{"decision_id":"missing-tf","decision_at":"2026-11-27T10:00:00Z","decision_type":"TRADE_CANDIDATE","direction":"BULLISH","timeframe":"H1","reference_price":100,"reference_bar_time":"2026-11-27T09:00:00Z","reference_available_at":"2026-11-27T10:00:00Z"}]
    result=attribute_shadow_decisions(d,{},as_of="2026-11-27T12:00:00Z",horizons=(1,))
    assert result["records"]==[]
    assert result["skipped"]==[{"decision_id":"missing-tf","reason":"TIMEFRAME_BARS_UNAVAILABLE"}]


def test_empty_timeframe_bars_are_distinguished_from_immature():
    d=[{"decision_id":"empty-tf","decision_at":"2026-11-27T10:00:00Z","decision_type":"TRADE_CANDIDATE","direction":"BULLISH","timeframe":"H1","reference_price":100,"reference_available_at":"2026-11-27T10:00:00Z"}]
    result=attribute_shadow_decisions(d,{"H1":[]},as_of="2026-11-27T12:00:00Z",horizons=(1,))
    assert result["records"]==[]
    assert result["skipped"]==[{"decision_id":"empty-tf","reason":"TIMEFRAME_BARS_EMPTY"}]


def test_outcome_attribution_rejects_reference_bar_after_availability():
 d=[{"decision_id":"bad-ref","decision_at":"2026-11-27T10:00:00Z","decision_type":"NO_TRADE","direction":"NEUTRAL","timeframe":"H1","reference_price":100,"reference_available_at":"2026-11-27T10:00:00Z","reference_bar_time":"2026-11-27T10:30:00Z"}]
 result=attribute_shadow_decisions(d,{"H1":[{"time":"2026-11-27T11:00:00Z","close":101}]},as_of="2026-11-27T12:00:00Z")
 assert result["records"]==[]
 assert result["skipped"][0]["reason"]=="REFERENCE_BAR_AFTER_AVAILABILITY"


def test_outcome_attribution_rejects_reference_without_availability_time():
 d=[{"decision_id":"missing-ref-time","decision_at":"2026-11-27T10:00:00Z","decision_type":"NO_TRADE","direction":"NEUTRAL","timeframe":"H1","reference_price":100}]
 result=attribute_shadow_decisions(d,{"H1":[{"time":"2026-11-27T11:00:00Z","close":101}]},as_of="2026-11-27T12:00:00Z")
 assert result["records"]==[]
 assert result["skipped"][0]["reason"]=="REFERENCE_AVAILABILITY_UNAVAILABLE"


def test_outcome_attribution_marks_legacy_barless_reference_provenance():
 d=[{"decision_id":"legacy-ref","decision_at":"2026-11-27T10:00:00Z","decision_type":"NO_TRADE","direction":"NEUTRAL","timeframe":"H1","reference_price":100,"reference_available_at":"2026-11-27T10:00:00Z"}]
 result=attribute_shadow_decisions(d,{"H1":[{"time":"2026-11-27T11:00:00Z","close":101},{"time":"2026-11-27T12:00:00Z","close":102}]},as_of="2026-11-27T12:00:00Z",horizons=(1,))
 assert result["records"][0]["reference_provenance_status"]=="LEGACY_AVAILABILITY_ONLY"


def test_outcome_attribution_excludes_duplicate_bar_timestamps():
 decision={"decision_id":"duplicate-bar","decision_at":"2026-11-27T10:00:00Z","decision_type":"NO_TRADE","direction":"NEUTRAL","timeframe":"H1","reference_price":100,"reference_bar_time":"2026-11-27T09:00:00Z","reference_available_at":"2026-11-27T10:00:00Z"}
 bars={"H1":[{"time":"2026-11-27T11:00:00Z","close":101},{"time":"2026-11-27T11:00:00Z","close":103},{"time":"2026-11-27T12:00:00Z","close":102}]}
 result=attribute_shadow_decisions([decision],bars,as_of="2026-11-27T12:00:00Z",horizons=(1,))
 assert result["records"][0]["status"]=="IMMATURE"
 assert result["skipped"][0]["reason"]=="DUPLICATE_BAR_TIMESTAMPS_EXCLUDED"


def test_outcome_attribution_rejects_information_cutoff_after_decision_time():
 decision={"decision_id":"bad-cutoff","decision_at":"2026-11-27T10:00:00Z","information_cutoff":"2026-11-27T10:01:00Z","decision_type":"NO_TRADE","direction":"NEUTRAL","timeframe":"H1","reference_price":100,"reference_bar_time":"2026-11-27T09:00:00Z","reference_available_at":"2026-11-27T09:30:00Z"}
 result=attribute_shadow_decisions([decision],{"H1":[{"time":"2026-11-27T11:00:00Z","close":101}]},as_of="2026-11-27T12:00:00Z")
 assert result["skipped"][0]["reason"]=="INFORMATION_CUTOFF_AFTER_DECISION"

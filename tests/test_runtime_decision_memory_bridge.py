from tempfile import TemporaryDirectory
from market_intelligence.runtime_decision_memory_bridge import persist_shadow_assessment

def test_persists_review_only_assessment():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-test-123","instrument":"EURUSD","selected_scenario_id":"SC-test","rationale":"Evidence alignment","decision_hash":"abc"}
    scenario={"bundle_hash":"sb","candidates":[]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}
    evidence={"evidence_hash":"ev","conflicts":[]}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence)
        assert result["status"]=="RECORDED_AND_READ_BACK"
        assert result["record"]["execution_status"]=="NOT_PERFORMED_BY_DECISION_MEMORY"
        assert result["record"]["authorization"]["status"]=="NOT_REQUESTED"

def test_persist_no_trade_assessment_and_idempotency():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"NO_TRADE","as_of":cutoff,"decision_id":"DEC-no-trade-456","instrument":"EURUSD","rationale":"No valid candidate","decision_hash":"def"}
    scenario={"bundle_hash":"sb","candidates":[{"scenario_id":"SC-x"}]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}
    evidence={"evidence_hash":"ev","conflicts":[]}
    with TemporaryDirectory() as root:
        first=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence)
        second=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence)
        assert first["record"]["decision_type"]=="NO_TRADE"
        assert second["status"]=="RECORDED_AND_READ_BACK"


def test_conditional_forecast_envelopes_are_analysis_refs_not_ledger_refs():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-forecast-refs-123","instrument":"EURUSD","selected_scenario_id":"SC-test","rationale":"Selected scenario"}
    scenario={"bundle_hash":"sb","candidates":[{"scenario_id":"SC-test","timeframe":"H1"}]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}; evidence={"evidence_hash":"ev","conflicts":[]}
    forecasts={"forecasts":[
        {"forecast_id":"FC-H1-a","timeframe":"H1","issued_at":cutoff,"available_at":"2026-01-01T11:00:00Z","calibration_status":"NOT_CALIBRATED"},
        {"forecast_id":"FC-M15-b","timeframe":"M15","issued_at":cutoff,"available_at":"2026-01-01T11:00:00Z"},
        {"forecast_id":"FC-H1-future","timeframe":"H1","issued_at":"2026-01-01T13:00:00Z","available_at":"2026-01-01T11:00:00Z"},
        {"forecast_id":"FC-H1-no-source-time","timeframe":"H1","issued_at":cutoff},
    ]}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence,forecasts=forecasts)
        assert result["record"]["forecast_refs"]==[]
        refs=result["record"]["analysis_refs"]
        assert [x["ref_id"] for x in refs]==["FC-H1-a"]
        assert refs[0]["reference_type"]=="DETERMINISTIC_CONDITIONAL_RANGE_ENVELOPE"
        assert refs[0]["scenario_id"]=="SC-test"


def test_blocked_candidate_risk_is_persisted_as_defer():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-risk-blocked-123","instrument":"EURUSD","selected_scenario_id":"SC-risk","rationale":"Market candidate"}
    scenario={"bundle_hash":"sb","candidates":[{"scenario_id":"SC-risk","timeframe":"H1"}]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}; evidence={"evidence_hash":"ev","conflicts":[]}
    risk={"status":"BLOCKED","reason_codes":["RISK_INPUTS_NOT_SUPPLIED"],"execution_authorized":False,"order_submission_allowed":False}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence,risk_review=risk)
        assert result["record"]["decision_type"]=="DEFER"
        assert result["record"]["decision_source_classification"]=="TRADE_CANDIDATE"
        assert result["record"]["risk_assessment"]["status"]=="BLOCKED"
        assert result["record"]["risk_assessment"]["reason_codes"]==["RISK_INPUTS_NOT_SUPPLIED"]
        assert result["record"]["authorization"]["status"]=="NOT_REQUESTED"
        assert result["record"]["execution_status"]=="NOT_PERFORMED_BY_DECISION_MEMORY"


def test_passed_candidate_risk_remains_shadow_candidate_only():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-risk-pass-123","instrument":"EURUSD","selected_scenario_id":"SC-risk","rationale":"Market candidate"}
    scenario={"bundle_hash":"sb","candidates":[{"scenario_id":"SC-risk","timeframe":"H1"}]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}; evidence={"evidence_hash":"ev","conflicts":[]}
    raw={"classification":"PASS_FOR_RISK_REVIEW","execution_authorized":False,"risk_review_summary":{"classification":"PASS_FOR_RISK_REVIEW","blocked_components":[]}}
    adapted={"status":"PASS_FOR_SHADOW_REVIEW","execution_authorized":False,"adapter_blockers":[],"risk_completeness_review":{"status":"PASS","required_components":["sizing"],"missing_or_blocked":[],"reason_codes":[]},"bridge":{"status":"PASS_FOR_SHADOW_REVIEW","execution_authorized":False,"order_submission_allowed":False}}
    risk={"status":"PASS_FOR_SHADOW_REVIEW","execution_authorized":False,"order_submission_allowed":False,"reason_codes":[],"risk_review":raw,"bridge":adapted}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence,risk_review=risk)
        assert result["record"]["decision_type"]=="TRADE_CANDIDATE"
        assert result["record"]["risk_assessment"]["status"]=="ASSESSED"
        assert result["record"]["authorization"]["status"]=="NOT_REQUESTED"
        assert result["record"]["execution_status"]=="NOT_PERFORMED_BY_DECISION_MEMORY"


def test_watch_and_review_classifications_are_preserved_as_defer_records():
    for source_classification in ("WATCH","REVIEW"):
        cutoff="2026-01-01T12:00:00Z"
        assessment={"classification":source_classification,"as_of":cutoff,"decision_id":"DEC-"+source_classification.lower()+"-1","instrument":"EURUSD","rationale":"Non-final market state"}
        with TemporaryDirectory() as root:
            result=persist_shadow_assessment(
                root,assessment,scenario_bundle={"bundle_hash":"sb","candidates":[]},
                context={"instrument":"EURUSD","bundle_hash":"ctx"},
                evidence={"evidence_hash":"ev","conflicts":[]},
            )
            assert result["record"]["decision_type"]=="DEFER"
            assert result["record"]["decision_source_classification"]==source_classification


def test_replay_does_not_overwrite_prior_immutable_decision_when_risk_changes():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-immutable-risk-1","instrument":"EURUSD","rationale":"Market candidate"}
    common={"scenario_bundle":{"bundle_hash":"sb","candidates":[]},"context":{"instrument":"EURUSD","bundle_hash":"ctx"},"evidence":{"evidence_hash":"ev","conflicts":[]}}
    with TemporaryDirectory() as root:
        first=persist_shadow_assessment(root,assessment,**common)
        changed=persist_shadow_assessment(
            root,assessment,**common,
            risk_review={"status":"BLOCKED","reason_codes":["RISK_INPUTS_NOT_SUPPLIED"],"execution_authorized":False,"order_submission_allowed":False},
        )
        assert first["record"]["decision_type"]=="DEFER"
        assert first["record"]["risk_assessment"]["status"]=="BLOCKED"
        assert changed["status"]=="IMMUTABLE_RECORD_CONFLICT"
        assert changed["revision_status"]=="RECORDED_AND_READ_BACK"
        assert changed["revision_id"].startswith("REV-")
        assert changed["current_risk_review_persisted"] is False
        from market_intelligence.decision_memory import list_decision_revisions
        revisions=list_decision_revisions(root)
        assert len(revisions)==1
        assert revisions[0]["decision_id"]=="DEC-immutable-risk-1"
        assert revisions[0]["proposed_snapshot"]["risk_assessment"]["status"]=="BLOCKED"
        assert changed["record"]["risk_assessment"]["status"]=="NOT_ASSESSED"


def test_selected_scenario_persists_point_in_time_market_reference():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-market-ref-123","instrument":"EURUSD","selected_scenario_id":"SC-ref","direction":"BULLISH","rationale":"Selected candidate"}
    scenario={"bundle_hash":"sb","candidates":[{"scenario_id":"SC-ref","timeframe":"H1","regime":"TREND","evidence":[{"close":1.105,"available_at":"2026-01-01T11:00:00Z","bar_time":"2026-01-01T10:00:00Z"}]}]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}; evidence={"evidence_hash":"ev","conflicts":[]}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence)
        record=result["record"]
        assert record["direction"]=="BULLISH"
        assert record["timeframe"]=="H1"
        assert record["reference_price"]==1.105
        assert record["reference_available_at"]=="2026-01-01T11:00:00Z"
        assert record["reference_bar_time"]=="2026-01-01T10:00:00Z"
        assert record["regime"]=="TREND"


def test_decision_persists_only_causal_methodology_evidence_refs():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"NO_TRADE","as_of":cutoff,"decision_id":"DEC-method-evidence-1","instrument":"EURUSD","rationale":"No candidate"}
    methodology_evidence=[
        {"evidence_id":"WY-1","methodology":"WYCKOFF","type":"structure","source":"local_pdf","source_group":"PDF-WYCKOFF","bias":"BULLISH","strength":"MODERATE","available_at":"2026-01-01T10:00:00Z","document_id":"doc-1","page_start":10},
        {"evidence_id":"ICT-1","methodology":"SMC_ICT","type":"liquidity_context","source":"local_pdf","source_group":"PDF-ICT","bias":"BEARISH","strength":"WEAK","available_at":"2026-01-01T13:00:00Z","document_id":"doc-2","page_start":20},
        {"evidence_id":"bad id","methodology":"WYCKOFF","type":"structure","source":"local_pdf","bias":"BULLISH","available_at":"2026-01-01T10:00:00Z"},
        {"evidence_id":"NO-TZ","methodology":"WYCKOFF","type":"structure","source":"local_pdf","bias":"BULLISH","available_at":"2026-01-01T10:00:00"},
    ]
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(
            root,assessment,scenario_bundle={"bundle_hash":"sb","candidates":[]},
            context={"instrument":"EURUSD","bundle_hash":"ctx"},
            evidence={"evidence_hash":"ev","conflicts":[]},
            methodology_evidence=methodology_evidence,
        )
        refs=result["record"]["evidence_refs"]
        assert [ref["ref_id"] for ref in refs]==["WY-1"]
        assert refs[0]["methodology"]=="WYCKOFF"
        assert refs[0]["decision_id"]=="DEC-method-evidence-1"
        assert refs[0]["available_at"]=="2026-01-01T10:00:00Z"


def test_selected_scenario_uses_latest_available_reference_from_unordered_evidence():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-latest-reference-123","instrument":"EURUSD","selected_scenario_id":"SC-ref-latest","direction":"BULLISH"}
    scenario={
        "bundle_hash":"sb",
        "candidates":[{
            "scenario_id":"SC-ref-latest",
            "timeframe":"H1",
            "regime":"TREND",
            "evidence":[
                {"close":1.101,"bar_time":"2026-01-01T09:00:00Z","available_at":"2026-01-01T10:00:00Z"},
                {"close":1.104,"bar_time":"2026-01-01T10:00:00Z","available_at":"2026-01-01T11:00:00Z"},
                {"close":1.199,"bar_time":"2026-01-01T12:00:00Z","available_at":"2026-01-01T13:00:00Z"},
            ],
        }],
    }
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(
            root,assessment,scenario_bundle=scenario,
            context={"instrument":"EURUSD","bundle_hash":"ctx"},
            evidence={"evidence_hash":"ev","conflicts":[]},
        )
        assert result["record"]["reference_price"]==1.104
        assert result["record"]["reference_available_at"]=="2026-01-01T11:00:00Z"
        assert result["record"]["reference_bar_time"]=="2026-01-01T10:00:00Z"


def test_missing_selected_scenario_does_not_create_false_forecast_association():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-missing-scenario-1","instrument":"EURUSD","selected_scenario_id":"SC-absent"}
    scenario={"bundle_hash":"sb","candidates":[]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}; evidence={"evidence_hash":"ev","conflicts":[]}
    forecasts={"forecasts":[{"forecast_id":"FC-H1-a","timeframe":"H1"},{"forecast_id":"FC-none","timeframe":None}]}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence,forecasts=forecasts)
        assert result["record"]["forecast_refs"]==[]
        assert result["record"]["scenario_refs"]==[{"scenario_id":"SC-absent","status":"SELECTED_REFERENCE_MISSING"}]


def test_missing_candidate_risk_review_cannot_persist_as_trade_candidate():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-missing-risk-123","instrument":"EURUSD","selected_scenario_id":"SC-missing-risk","direction":"BULLISH","rationale":"Market candidate"}
    scenario={"bundle_hash":"sb","candidates":[{"scenario_id":"SC-missing-risk","timeframe":"H1"}]}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context={"instrument":"EURUSD","bundle_hash":"ctx"},evidence={"evidence_hash":"ev","conflicts":[]})
        assert result["record"]["decision_type"]=="DEFER"
        assert result["record"]["decision_source_classification"]=="TRADE_CANDIDATE"
        assert result["record"]["risk_assessment"]["status"]=="BLOCKED"
        assert result["record"]["risk_assessment"]["reason_codes"]==["RISK_REVIEW_NOT_SUPPLIED"]


def test_gate_blocked_market_candidate_is_persisted_as_defer_with_original_context():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"DEFER","market_classification":"TRADE_CANDIDATE","market_direction":"BULLISH","market_selected_scenario_id":"SC-original","market_decision_hash":"market-hash","as_of":cutoff,"decision_id":"DEC-admission-block-1","instrument":"EURUSD","admission_assessment":{"status":"BLOCKED","blockers":["PORTFOLIO_RISK"],"candidate_admission":"BLOCKED"},"rationale":"Candidate deferred"}
    scenario={"bundle_hash":"sb","candidates":[{"scenario_id":"SC-original","timeframe":"H1","regime":"TREND"}]}
    risk={"status":"PASS_FOR_SHADOW_REVIEW","execution_authorized":False,"order_submission_allowed":False,"reason_codes":[],"risk_review":{"classification":"PASS_FOR_RISK_REVIEW","execution_authorized":False,"risk_review_summary":{"classification":"PASS_FOR_RISK_REVIEW","blocked_components":[]}},"bridge":{"status":"PASS_FOR_SHADOW_REVIEW","execution_authorized":False,"adapter_blockers":[],"risk_completeness_review":{"status":"PASS"},"bridge":{"status":"PASS_FOR_SHADOW_REVIEW","execution_authorized":False,"order_submission_allowed":False}}}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context={"instrument":"EURUSD","bundle_hash":"ctx"},evidence={"evidence_hash":"ev","conflicts":[]},risk_review=risk)
        record=result["record"]
        assert record["decision_type"]=="DEFER"
        assert record["decision_source_classification"]=="TRADE_CANDIDATE"
        assert record["direction"]=="BULLISH"
        assert record["scenario_refs"]==[{"scenario_id":"SC-original","status":"NOT_ADMITTED_GATE_BLOCKED","timeframe":"H1"}]
        assert record["admission_assessment"]["blockers"]==["PORTFOLIO_RISK"]
        assert record["risk_assessment"]["status"]=="ASSESSED"


def test_decision_memory_links_only_persisted_forecast_ledger_records(tmp_path):
    from market_intelligence.forecast_record_builder import draft_forecast_record
    from market_intelligence.forecast_ledger import record_forecast
    cutoff="2026-11-28T12:00:00Z"
    scenario={"scenario_id":"SC-ledger","hypothesis":"BULLISH","statement":"Close above target","trigger":"close above 1.1","invalidation":"close below 1.0"}
    evaluation={"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"H1","field":"close","operator":"gt","threshold":1.12}
    record=draft_forecast_record(instrument="EURUSD",timeframe="H1",model_version="miats-review/1",scenario=scenario,information_cutoff=cutoff,issued_at=cutoff,horizon_start_at=cutoff,horizon_end_at="2026-11-28T13:00:00Z",evaluation=evaluation,evidence_graph={"as_of":cutoff,"nodes":[{"node_id":"ev-ledger","available_at":"2026-11-28T11:59:00Z"}]})
    forecast_root=tmp_path/"forecast_ledger"
    record_forecast(forecast_root,record)
    assessment={"classification":"TRADE_CANDIDATE","as_of":cutoff,"decision_id":"DEC-ledger-link-1","instrument":"EURUSD","selected_scenario_id":"SC-ledger","direction":"BULLISH","rationale":"Reviewed market candidate"}
    bundle={"bundle_hash":"sb","candidates":[{"scenario_id":"SC-ledger","timeframe":"H1"}]}
    with TemporaryDirectory() as memory_root:
        result=persist_shadow_assessment(memory_root,assessment,scenario_bundle=bundle,context={"instrument":"EURUSD","bundle_hash":"ctx"},evidence={"evidence_hash":"ev","conflicts":[]},persisted_forecast_records=[{"forecast_id":record["forecast_id"],"scenario_id":"SC-ledger","timeframe":"H1","record_type":"FORECAST"}],forecast_root=forecast_root)
        saved=result["record"]
        assert saved["forecast_refs"]==[{"forecast_id":record["forecast_id"],"timeframe":"H1","scenario_id":"SC-ledger"}]
        assert saved["decision_type"]=="DEFER"


def test_no_trade_decision_uses_latest_causal_context_bar_as_reference():
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"NO_TRADE","as_of":cutoff,"decision_id":"DEC-no-trade-reference-1","instrument":"EURUSD","direction":"NEUTRAL","rationale":"No directional edge"}
    context={"instrument":"EURUSD","bundle_hash":"ctx","timeframes":{"H1":{"latest_regime":"RANGE","features":[
        {"time":"2026-01-01T09:00:00Z","available_at":"2026-01-01T10:00:00Z","close":1.1000,"regime":"RANGE"},
        {"time":"2026-01-01T10:00:00Z","available_at":"2026-01-01T11:00:00Z","close":1.1010,"regime":"RANGE"},
        {"time":"2026-01-01T12:00:00Z","available_at":"2026-01-01T13:00:00Z","close":1.1990,"regime":"TREND"},
    ]}}}
    with TemporaryDirectory() as root:
        result=persist_shadow_assessment(root,assessment,scenario_bundle={"bundle_hash":"sb","candidates":[]},context=context,evidence={"evidence_hash":"ev","conflicts":[]})
        record=result["record"]
        assert record["decision_type"]=="NO_TRADE"
        assert record["timeframe"]=="H1"
        assert record["reference_price"]==1.1010
        assert record["reference_available_at"]=="2026-01-01T11:00:00Z"
        assert record["reference_bar_time"]=="2026-01-01T10:00:00Z"
        assert record["regime"]=="RANGE"


def test_decision_revision_conflict_does_not_change_original_parent_hash():
    import hashlib
    from market_intelligence.decision_memory import load_decision,list_decision_revisions,_canonical
    cutoff="2026-01-01T12:00:00Z"
    assessment={"classification":"NO_TRADE","as_of":cutoff,"decision_id":"DEC-revision-parent-hash-1","instrument":"EURUSD","rationale":"original"}
    common={"scenario_bundle":{"bundle_hash":"sb","candidates":[]},"context":{"instrument":"EURUSD","bundle_hash":"ctx"},"evidence":{"evidence_hash":"ev","conflicts":[]}}
    with TemporaryDirectory() as root:
        original=persist_shadow_assessment(root,assessment,**common)
        original_hash=hashlib.sha256(_canonical(original["record"])).hexdigest()
        changed=dict(assessment);changed["rationale"]="new replay observation"
        revised=persist_shadow_assessment(root,changed,**common)
        saved=load_decision(root,assessment["decision_id"])
        revisions=list_decision_revisions(root,decision_id=assessment["decision_id"])
        assert revised["status"]=="IMMUTABLE_RECORD_CONFLICT"
        assert hashlib.sha256(_canonical(saved)).hexdigest()==original_hash
        assert len(revisions)==1
        assert revisions[0]["previous_payload_sha256"]!=revisions[0]["proposed_payload_sha256"]


def test_legacy_decision_load_validates_reference_without_rewriting_original_timestamp(tmp_path):
    import hashlib,json
    from market_intelligence.decision_memory import _canonical
    assessment={"classification":"NO_TRADE","as_of":"2026-01-01T12:00:00Z","decision_id":"DEC-legacy-reference-1","instrument":"EURUSD","rationale":"Legacy record"}
    scenario={"bundle_hash":"sb","candidates":[]}
    context={"instrument":"EURUSD","bundle_hash":"ctx"}
    evidence={"evidence_hash":"ev","conflicts":[]}
    with TemporaryDirectory() as root:
        record=persist_shadow_assessment(root,assessment,scenario_bundle=scenario,context=context,evidence=evidence)["record"]
        legacy=dict(record)
        legacy["reference_price"]=1.1
        legacy["reference_available_at"]="2026-01-01T12:00:00+01:00"
        legacy.pop("reference_bar_time",None)
        # Simulate a historically stored payload that predates reference_bar_time.
        from market_intelligence.decision_memory import record_decision
        decision_path=record_decision(root,record)
        envelope=json.loads(decision_path.read_text(encoding="utf-8"))
        envelope["payload"]=legacy
        envelope["payload_sha256"]=hashlib.sha256(_canonical(legacy)).hexdigest()
        decision_path.write_text(_canonical(envelope).decode("utf-8"),encoding="utf-8")
        from market_intelligence.decision_memory import load_decision
        loaded=load_decision(root,legacy["decision_id"])
        assert loaded["reference_available_at"]=="2026-01-01T12:00:00+01:00"
        assert "reference_bar_time" not in loaded


def test_new_reference_tuple_requires_bar_time_and_causal_order(tmp_path):
    import pytest
    from market_intelligence.decision_memory import DecisionMemoryError,record_decision
    assessment={"classification":"NO_TRADE","as_of":"2026-01-01T12:00:00Z","decision_id":"DEC-reference-validation-1","instrument":"EURUSD","rationale":"Validation"}
    result=persist_shadow_assessment(tmp_path,assessment,scenario_bundle={"bundle_hash":"sb","candidates":[]},context={"instrument":"EURUSD","bundle_hash":"ctx"},evidence={"evidence_hash":"ev","conflicts":[]})["record"]
    partial=dict(result);partial["reference_price"]=1.1;partial["reference_available_at"]="2026-01-01T11:00:00Z"
    with pytest.raises(DecisionMemoryError,match="bar time and availability together"):
        record_decision(tmp_path,partial)



def test_selected_scenario_reference_rejects_bar_after_availability(tmp_path):
    import pytest
    from market_intelligence.decision_memory import DecisionMemoryError,record_decision
    cutoff="2026-01-01T12:00:00Z"
    record={"decision_id":"DEC-invalid-reference-order","instrument":"EURUSD",
        "decision_at":cutoff,"recorded_at":cutoff,"information_cutoff":cutoff,
        "decision_type":"NO_TRADE","actor":{"type":"SYSTEM","id":"test"},
        "rationale":"Invalid causal tuple","scenario_refs":[],"forecast_refs":[],
        "analysis_refs":[],"evidence_refs":[],"disagreements":{},"risk_assessment":{"status":"NOT_ASSESSED"},
        "authorization":{"status":"NOT_REQUESTED"},"context_refs":{},
        "reference_price":1.1,"reference_available_at":"2026-01-01T11:00:00Z",
        "reference_bar_time":"2026-01-01T11:30:00Z"}
    with pytest.raises(DecisionMemoryError,match="cannot follow reference availability"):
        record_decision(tmp_path,record)

from market_intelligence.multi_asset_intelligence import build_multi_asset_intelligence


RETURNS = [
    -0.03, -0.01, 0.02, 0.04, 0.01, -0.02, 0.03, 0.05, -0.04, 0.02,
    0.01, -0.01, 0.04, -0.03, 0.02, 0.01, -0.02, 0.03, 0.04, -0.01,
    0.02, -0.04, 0.01, 0.03, -0.02, 0.04, 0.01, -0.03, 0.02, 0.05,
]
AS_OF = "2026-12-02T10:00:00Z"


def inputs():
    return {
        "assessments": [
            {"instrument": symbol, "as_of": AS_OF, "opportunities": [{
                "instrument": symbol, "opportunity_id": "op-" + symbol,
                "scenario_id": "scenario-" + symbol, "classification": "HIGH_QUALITY",
                "score": score, "blockers": [], "conflicts": [],
            }]}
            for symbol, score in (("EURUSD", 80), ("GBPUSD", 75))
        ],
        "stop_risk_by_symbol": {"EURUSD": "10", "GBPUSD": "12"},
        "returns_by_symbol": {
            "EURUSD": RETURNS, "GBPUSD": [x * 0.98 for x in RETURNS],
        },
        "return_observation_cutoff": "2026-12-02T09:00:00Z",
        "portfolio_contract_inputs": {
            "account_currency": "USD",
            "instrument_specs": {
                "EURUSD": {
                    "calculation_mode": "FOREX", "base_currency": "EUR",
                    "quote_currency": "USD", "contract_size": "100000",
                    "source": "broker-symbol-metadata", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "spec-eurusd",
                    "observed_at": AS_OF,
                },
                "GBPUSD": {
                    "calculation_mode": "FOREX", "base_currency": "GBP",
                    "quote_currency": "USD", "contract_size": "100000",
                    "source": "broker-symbol-metadata", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "spec-gbpusd",
                    "observed_at": AS_OF,
                },
            },
            "marks": {
                "EURUSD": {"price": "1.1", "observed_at": AS_OF, "source": "bar", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "mark-eurusd"},
                "GBPUSD": {"price": "1.25", "observed_at": AS_OF, "source": "bar", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "mark-gbpusd"},
            },
            "fx_snapshots": [
                {"base_currency": "EUR", "quote_currency": "USD", "rate": "1.1",
                 "observed_at": AS_OF, "source": "fx", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "fx-eurusd"},
                {"base_currency": "GBP", "quote_currency": "USD", "rate": "1.25",
                 "observed_at": AS_OF, "source": "fx", "quality_status": "VALID", "freshness_status": "FRESH", "snapshot_id": "fx-gbpusd"},
            ],
            "pending_orders_verified_absent": True,
            "open_positions_verified_absent": True,
            "broker_pending_orders_verified_absent": True,
        },
    }


def test_complete_portfolio_exposure_keeps_cross_asset_review_available():
    args = inputs()
    result = build_multi_asset_intelligence(
        assessments=args["assessments"], as_of=AS_OF,
        stop_risk_by_symbol=args["stop_risk_by_symbol"],
        returns_by_symbol=args["returns_by_symbol"],
        return_observation_cutoff=args["return_observation_cutoff"],
        portfolio_contract_inputs=args["portfolio_contract_inputs"],
    )
    assert result["correlation_evidence_complete"] is True
    assert result["portfolio_exposure_complete"] is True
    assert result["review_evidence_complete"] is True
    assert result["portfolio_contract_exposure"]["status"] == "PASS_FOR_REVIEW"


def test_incomplete_broker_order_state_defers_multi_asset_shortlist():
    args = inputs()
    args["portfolio_contract_inputs"]["broker_pending_orders_verified_absent"] = False
    result = build_multi_asset_intelligence(
        assessments=args["assessments"], as_of=AS_OF,
        stop_risk_by_symbol=args["stop_risk_by_symbol"],
        returns_by_symbol=args["returns_by_symbol"],
        return_observation_cutoff=args["return_observation_cutoff"],
        portfolio_contract_inputs=args["portfolio_contract_inputs"],
    )
    assert result["correlation_evidence_complete"] is True
    assert result["portfolio_exposure_complete"] is False
    assert result["review_evidence_complete"] is False
    assert result["opportunity_universe"]["selected_for_review"] == []
    assert result["opportunity_universe"]["selection_status"] == "DEFERRED_PORTFOLIO_EXPOSURE_INCOMPLETE"

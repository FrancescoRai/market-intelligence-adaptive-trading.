"""Composable review-only risk pipeline; no execution authorization."""
from __future__ import annotations
from dataclasses import asdict
from datetime import datetime
from typing import Any
from .risk_engine import calculate_candidate_position_size, RiskPolicy, TradeProposal
from .risk_portfolio_guard import PortfolioExposurePolicy, assess_portfolio_exposure
from .account_state_risk_guard import AccountStateRiskPolicy, assess_account_state
from .daily_loss_risk_guard import DailyLossPolicy, assess_daily_loss, DailyLossResult
from .drawdown_risk_guard import DrawdownPolicy, assess_drawdown, DrawdownResult
from .transaction_cost_risk_guard import TransactionCostPolicy, assess_transaction_cost
from .correlation_snapshot_contract import CorrelationDataSnapshot,CorrelationPolicy,review_point_in_time_correlation

def assess_candidate_risk(
    account: Any, instrument: Any, policy: RiskPolicy, proposal: TradeProposal,
    exposure_snapshot: Any, exposure_policy: PortfolioExposurePolicy, *,
    account_state_policy: AccountStateRiskPolicy|None=None,
    daily_loss_policy: DailyLossPolicy|None=None,daily_loss_baseline: Any=None,
    drawdown_policy: DrawdownPolicy|None=None,high_water_snapshot: Any=None,
    risk_reference_store_path: str|None=None,capture_daily_baseline_if_missing: bool=False,
    transaction_cost_policy: TransactionCostPolicy|None=None,quote_snapshot: Any=None,
    correlation_policy: CorrelationPolicy|None=None,correlation_snapshot: CorrelationDataSnapshot|None=None,
    correlation_decision_at: str|None=None,
    circuit_breaker_events: tuple[str,...]=(),circuit_breaker_previous_state: str="CLOSED",circuit_breaker_manual_reset: bool=False,circuit_breaker_store_path: str|None=None,
    aggregate_risk_instruments: dict|None=None,aggregate_risk_limit: Any=None,
    pending_orders_verified_absent: bool=False,
    pending_orders: tuple=(),pending_order_max_age_seconds: int|None=None,
    projected_margin_policy: Any=None,candidate_margin_requirement: Any=None,margin_calculation_basis: str="unknown",
    margin_estimate_max_age_seconds: int|None=None,
    audit_path: str|None=None,recorded_at: str|None=None,
    risk_profile: Any=None,risk_profile_approval_reference: str|None=None,risk_profile_account_scope: str|None=None,
    currency_exposure_native: dict|None=None,fx_conversion_snapshots: tuple|None=None,currency_exposure_decision_at: str|None=None,currency_exposure_account_currency: str|None=None,
    broker_metadata_input: dict|None=None,
)->dict:
    reference_store_errors=[];store_error_block=False
    if risk_reference_store_path is not None:
        from .risk_reference_store import RiskReferenceStore,RiskReferenceStoreError
        store=RiskReferenceStore(risk_reference_store_path)
        try:
            if daily_loss_policy is not None and daily_loss_baseline is None:
                daily_loss_baseline=store.get_daily_baseline(account, as_of=recorded_at)
                if daily_loss_baseline is None and capture_daily_baseline_if_missing:
                    if recorded_at is not None and datetime.fromisoformat(account.envelope.received_at.replace("Z", "+00:00")) > datetime.fromisoformat(recorded_at.replace("Z", "+00:00")):
                        raise RiskReferenceStoreError("daily baseline input was received after decision cutoff")
                    daily_loss_baseline=store.capture_daily_baseline(account,recorded_at=recorded_at)
            if drawdown_policy is not None and high_water_snapshot is None:
                store.update_high_water(account,recorded_at=recorded_at,as_of=recorded_at);high_water_snapshot=store.get_high_water(account,as_of=recorded_at)
        except RiskReferenceStoreError as exc:
            reference_store_errors.append(str(exc));store_error_block=True
    sizing=calculate_candidate_position_size(account,instrument,policy,proposal)
    portfolio=assess_portfolio_exposure(exposure_snapshot,sizing,exposure_policy,symbol=proposal.symbol)
    account_state=assess_account_state(account,account_state_policy) if account_state_policy is not None else None
    daily_loss=assess_daily_loss(account,daily_loss_baseline,daily_loss_policy) if daily_loss_policy is not None and daily_loss_baseline is not None else None
    if daily_loss_policy is not None and daily_loss_baseline is None:
        daily_loss=DailyLossResult("BLOCKED",("DAILY_BASELINE_REQUIRED",),None,getattr(account,"equity",None),None,None,None,getattr(getattr(account,"envelope",None),"snapshot_id",None),None)
    drawdown=assess_drawdown(account,high_water_snapshot,drawdown_policy) if drawdown_policy is not None and high_water_snapshot is not None else None
    if drawdown_policy is not None and high_water_snapshot is None:
        drawdown=DrawdownResult("BLOCKED",("HIGH_WATER_SNAPSHOT_REQUIRED",),None,getattr(account,"equity",None),None,None,None,getattr(getattr(account,"envelope",None),"snapshot_id",None))
    transaction_cost=assess_transaction_cost(quote_snapshot,transaction_cost_policy)
    correlation=review_point_in_time_correlation(correlation_snapshot,correlation_policy,decision_at=correlation_decision_at or recorded_at) if correlation_policy is not None else None
    from .circuit_breaker_review import assess_circuit_breaker,CircuitBreakerPolicy
    circuit_breaker_store_state=None
    if circuit_breaker_store_path is not None:
        from .circuit_breaker_store import CircuitBreakerStore
        circuit_breaker_store_state=(CircuitBreakerStore(circuit_breaker_store_path).read_at(recorded_at)
                                     if recorded_at is not None else CircuitBreakerStore(circuit_breaker_store_path).read_latest())
        circuit_breaker_previous_state=circuit_breaker_store_state.get("state","OPEN")
        if circuit_breaker_store_state.get("fail_safe"):
            circuit_breaker_events=tuple(circuit_breaker_events)+tuple(circuit_breaker_store_state.get("reason_codes",("BREAKER_STORE_FAIL_SAFE",)))
    circuit_breaker=assess_circuit_breaker(events=circuit_breaker_events,policy=CircuitBreakerPolicy(),previous_state=circuit_breaker_previous_state,manual_reset=circuit_breaker_manual_reset)
    aggregate_risk=None
    if aggregate_risk_instruments is not None:
        from .aggregate_stop_risk import assess_aggregate_stop_risk
        aggregate_risk=assess_aggregate_stop_risk(account,exposure_snapshot,aggregate_risk_instruments,sizing,max_risk_amount=aggregate_risk_limit,pending_orders_verified_absent=pending_orders_verified_absent,pending_orders=pending_orders,as_of=recorded_at,pending_order_max_age_seconds=pending_order_max_age_seconds)
    projected_margin=None
    if projected_margin_policy is not None:
        from .projected_margin_review import assess_projected_margin
        projected_margin=assess_projected_margin(account,candidate_margin_requirement,projected_margin_policy,
            calculation_basis=margin_calculation_basis,candidate_sizing=sizing,proposal=proposal,as_of=recorded_at,
            evidence_max_age_seconds=margin_estimate_max_age_seconds)
    fx_review=None
    if currency_exposure_native is not None or fx_conversion_snapshots is not None:
        from .currency_exposure_contract import convert_currency_exposure
        if currency_exposure_native is None or fx_conversion_snapshots is None:
            fx_review={"status":"BLOCKED","reason_codes":["FX_EXPOSURE_AND_SNAPSHOT_PAIR_REQUIRED"],"execution_authorized":False}
        else:
            try:
                fx_review=asdict(convert_currency_exposure(currency_exposure_native,currency_exposure_account_currency or getattr(account,"currency",""),fx_conversion_snapshots,currency_exposure_decision_at or recorded_at or proposal.created_at))
            except Exception as exc:
                fx_review={"status":"BLOCKED","reason_codes":["FX_CONVERSION_REVIEW_EXCEPTION"],"error_type":type(exc).__name__,"execution_authorized":False}
    broker_review=None
    if broker_metadata_input is not None:
        from .broker_metadata_contract import validate_broker_metadata
        try:
            broker_review=asdict(validate_broker_metadata(**broker_metadata_input))
        except Exception as exc:
            broker_review={"status":"BLOCKED","reason_codes":["BROKER_METADATA_REVIEW_EXCEPTION"],"error_type":type(exc).__name__,"execution_authorized":False}
    risk_profile_review=None
    if risk_profile is not None:
        from .risk_configuration_profile import validate_risk_profile
        profile_controls={
          "sizing":sizing.status=="SIZED_CANDIDATE",
          "portfolio_exposure":portfolio.status=="PASS_FOR_RISK_REVIEW",
          "account_state":account_state is not None and account_state.status=="PASS_ACCOUNT_STATE_REVIEW",
          "daily_loss":daily_loss is not None and daily_loss.status=="PASS_DAILY_LOSS_REVIEW",
          "drawdown":drawdown is not None and drawdown.status=="PASS_DRAWDOWN_REVIEW",
          "transaction_cost":transaction_cost is not None and transaction_cost.status=="PASS_TRANSACTION_COST_REVIEW",
          "correlation":correlation is not None and correlation.get("status")=="NO_HIGH_CORRELATION_PAIRS",
          "aggregate_stop_risk":aggregate_risk is not None and aggregate_risk.status=="PASS_FOR_RISK_REVIEW",
          "projected_margin":projected_margin is not None and projected_margin.status=="PASS_FOR_RISK_REVIEW",
          "circuit_breaker":circuit_breaker.state=="CLOSED",
          "risk_reference_store":risk_reference_store_path is not None and not store_error_block,
          "currency_exposure":fx_review is not None and fx_review.get("status")=="PASS_FOR_RISK_REVIEW",
          "broker_metadata":broker_review is not None and broker_review.get("status")=="PASS_FOR_RISK_REVIEW",
        }
        risk_profile_review=asdict(validate_risk_profile(
            risk_profile,
            profile_controls,
            account_scope=risk_profile_account_scope or getattr(account,"account_scope",""),
            approval_reference=risk_profile_approval_reference or "",
        ))
    blocked=(store_error_block or sizing.status!="SIZED_CANDIDATE" or portfolio.status!="PASS_FOR_RISK_REVIEW"
      or (account_state is not None and account_state.status!="PASS_ACCOUNT_STATE_REVIEW")
      or (daily_loss is not None and daily_loss.status!="PASS_DAILY_LOSS_REVIEW")
      or (drawdown is not None and drawdown.status!="PASS_DRAWDOWN_REVIEW")
      or (transaction_cost is not None and transaction_cost.status!="PASS_TRANSACTION_COST_REVIEW")
      or (correlation is not None and correlation.get("status") not in {"NO_HIGH_CORRELATION_PAIRS"})
      or circuit_breaker.state=="OPEN"
      or (aggregate_risk is not None and aggregate_risk.status!="PASS_FOR_RISK_REVIEW")
      or (projected_margin is not None and projected_margin.status!="PASS_FOR_RISK_REVIEW")
      or (risk_profile_review is not None and risk_profile_review["status"]!="PASS_PROFILE_REVIEW")
      or (fx_review is not None and fx_review["status"]!="PASS_FOR_RISK_REVIEW")
      or (broker_review is not None and broker_review["status"]!="PASS_FOR_RISK_REVIEW"))
    result={"schema_version":"candidate-risk-review/0.3.0","as_of":recorded_at,"classification":"BLOCKED" if blocked else "PASS_FOR_RISK_REVIEW",
      "sizing":asdict(sizing),"portfolio_exposure":asdict(portfolio),
      "account_state_review":asdict(account_state) if account_state is not None else None,
      "daily_loss_review":asdict(daily_loss) if daily_loss is not None else None,
      "drawdown_review":asdict(drawdown) if drawdown is not None else None,
      "transaction_cost_review":asdict(transaction_cost) if transaction_cost is not None else None,
      "daily_loss_policy":({"max_loss_fraction":str(daily_loss_policy.max_loss_fraction),"max_loss_amount":str(daily_loss_policy.max_loss_amount) if daily_loss_policy.max_loss_amount is not None else None} if daily_loss_policy is not None else None),
      "correlation_review":correlation,"aggregate_stop_risk_review":asdict(aggregate_risk) if aggregate_risk is not None else None,"projected_margin_review":asdict(projected_margin) if projected_margin is not None else None,
      "projected_margin_policy":({"minimum_free_margin_after":str(projected_margin_policy.minimum_free_margin_after),"minimum_margin_level_percent_after":str(projected_margin_policy.minimum_margin_level_percent_after) if projected_margin_policy.minimum_margin_level_percent_after is not None else None} if projected_margin_policy is not None else None),
      "risk_configuration_profile_review":risk_profile_review,"currency_exposure_review":fx_review,"broker_metadata_review":broker_review,"circuit_breaker_review":asdict(circuit_breaker),"circuit_breaker_store_state":circuit_breaker_store_state,"risk_reference_store_errors":reference_store_errors,
      "execution_authorized":False,"limitations":["Review-only; never authorizes or places orders.","Current account-state is not projected candidate margin.","UTC reference day is not broker-session rollover.","Spread is quote-based; slippage allowance is not a forecast.","Correlation review requires externally validated, aligned, point-in-time return snapshots; pairwise results are not portfolio VaR or hedge analysis."]}
    component_statuses={
      "sizing":sizing.status,
      "portfolio_exposure":portfolio.status,
      "account_state":account_state.status if account_state is not None else "NOT_CONFIGURED",
      "daily_loss":daily_loss.status if daily_loss is not None else "NOT_CONFIGURED",
      "drawdown":drawdown.status if drawdown is not None else "NOT_CONFIGURED",
      "transaction_cost":transaction_cost.status if transaction_cost is not None else "NOT_CONFIGURED",
      "correlation":correlation.get("status") if correlation is not None else "NOT_CONFIGURED",
      "aggregate_stop_risk":aggregate_risk.status if aggregate_risk is not None else "NOT_CONFIGURED",
      "projected_margin":projected_margin.status if projected_margin is not None else "NOT_CONFIGURED",
      "risk_configuration_profile":risk_profile_review["status"] if risk_profile_review is not None else "NOT_CONFIGURED",
      "currency_exposure":fx_review["status"] if fx_review is not None else "NOT_CONFIGURED",
      "broker_metadata":broker_review["status"] if broker_review is not None else "NOT_CONFIGURED",
      "circuit_breaker":circuit_breaker.state,
      "risk_reference_store":"BLOCKED" if store_error_block else ("NOT_CONFIGURED" if risk_reference_store_path is None else "PASS_FOR_RISK_REVIEW"),
    }
    blocked_components=[name for name,status in component_statuses.items() if status not in {"NOT_CONFIGURED","SIZED_CANDIDATE","PASS_FOR_RISK_REVIEW","PASS_ACCOUNT_STATE_REVIEW","PASS_DAILY_LOSS_REVIEW","PASS_DRAWDOWN_REVIEW","PASS_TRANSACTION_COST_REVIEW","NO_HIGH_CORRELATION_PAIRS","CLOSED","PASS_PROFILE_REVIEW"}]
    # Collect nested reason-code arrays into a deterministic, registry-backed summary.
    raw_reason_codes=[]
    def _collect_reason_codes(node):
        if isinstance(node,dict):
            for key,value in node.items():
                if key=="reason_codes" and isinstance(value,(list,tuple)):
                    raw_reason_codes.extend(value)
                else:_collect_reason_codes(value)
        elif isinstance(node,(list,tuple)):
            for value in node:_collect_reason_codes(value)
    _collect_reason_codes(result)
    from .risk_reason_code_registry import normalize_reason_codes
    normalized_reason_codes=normalize_reason_codes(raw_reason_codes)
    result["risk_review_summary"]={"schema_version":"risk-review-summary/0.2.0","classification":result["classification"],"component_statuses":component_statuses,"blocked_components":blocked_components,"configured_optional_controls":[name for name,status in component_statuses.items() if status!="NOT_CONFIGURED"],"reason_codes":normalized_reason_codes,"execution_authorized":False}
    from .risk_review_envelope_contract import validate_risk_review_envelope
    envelope_validation=validate_risk_review_envelope(result)
    result["envelope_validation"]=envelope_validation
    if envelope_validation["status"]!="VALID_REVIEW_ENVELOPE":
        result["classification"]="BLOCKED"
        result["risk_review_summary"]["classification"]="BLOCKED"
        result["risk_review_summary"]["reason_codes"]=normalize_reason_codes(raw_reason_codes+envelope_validation["reason_codes"])
        result["risk_review_summary"]["blocked_components"].append("risk_review_envelope")
    if audit_path is not None:
        from .risk_review_audit import append_risk_review
        result["audit_record"]=append_risk_review(audit_path,result,recorded_at=recorded_at)
    return result

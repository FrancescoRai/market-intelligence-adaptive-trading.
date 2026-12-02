from market_intelligence.portfolio_shortlist_risk_review import apply_portfolio_risk_budget_review

def review():
 return {"as_of":"2026-11-30T12:00:00Z","selected":[{"instrument":"XAUUSD","opportunity_id":"o1"}]}
def test_missing_risk_input_fails_closed():
 r=apply_portfolio_risk_budget_review(portfolio_review=review(),risk_inputs={},as_of="2026-11-30T12:00:00Z")
 assert r["risk_review_results"][0]["status"]=="BLOCKED"
def test_budget_pass_remains_non_authorizing():
 t="2026-11-30T12:00:00Z"
 inputs={"XAUUSD":{"as_of":t,"portfolio_snapshot_id":"account-1","account_scope":"broker/server/account-1","source":"broker-account-snapshot","observed_at":t,"max_snapshot_age_seconds":120,"equity":1000,"open_risk":10,"proposed_risk":5,"max_risk_fraction":.02,"max_total_risk_fraction":.05}}
 r=apply_portfolio_risk_budget_review(portfolio_review=review(),risk_inputs=inputs,as_of=t)
 row=r["risk_review_results"][0]
 assert row["status"]=="PASS_FOR_RISK_REVIEW"
 assert row["risk_gate"]["execution_authorized"] is False
 assert r["live_trading_enabled"] is False
def test_budget_overrun_blocks():
 t="2026-11-30T12:00:00Z"
 inputs={"XAUUSD":{"as_of":t,"portfolio_snapshot_id":"account-1","account_scope":"broker/server/account-1","source":"broker-account-snapshot","observed_at":t,"max_snapshot_age_seconds":120,"equity":1000,"open_risk":40,"proposed_risk":20,"max_risk_fraction":.02,"max_total_risk_fraction":.05}}
 r=apply_portfolio_risk_budget_review(portfolio_review=review(),risk_inputs=inputs,as_of=t)
 assert r["risk_review_results"][0]["status"]=="BLOCKED"


def test_shortlist_reserves_risk_between_candidates_in_rank_order():
 t="2026-11-30T12:00:00Z"
 portfolio={"as_of":t,"selected":[{"instrument":"A","opportunity_id":"a"},{"instrument":"B","opportunity_id":"b"}]}
 common={"as_of":t,"portfolio_snapshot_id":"snapshot-1","account_scope":"broker/server/account-1","source":"broker-account-snapshot","observed_at":t,"max_snapshot_age_seconds":120,
  "equity":1000,"open_risk":0,"max_risk_fraction":.03,"max_total_risk_fraction":.03}
 inputs={"A":{**common,"proposed_risk":20},"B":{**common,"proposed_risk":15}}
 result=apply_portfolio_risk_budget_review(portfolio_review=portfolio,risk_inputs=inputs,as_of=t)
 assert [row["status"] for row in result["risk_review_results"]]==["PASS_FOR_RISK_REVIEW","BLOCKED"]
 assert result["risk_review_results"][1]["risk_gate"]["errors"]==["combined risk exceeds portfolio budget"]
 assert result["risk_review_results"][1]["reserved_risk_before"]=="20"


def test_mixed_account_snapshots_block_the_whole_shortlist():
 t="2026-11-30T12:00:00Z"
 portfolio={"as_of":t,"selected":[{"instrument":"A","opportunity_id":"a"},{"instrument":"B","opportunity_id":"b"}]}
 common={"as_of":t,"account_scope":"broker/server/account-1","source":"broker-account-snapshot","observed_at":t,"max_snapshot_age_seconds":120,"equity":1000,"open_risk":0,
  "proposed_risk":5,"max_risk_fraction":.03,"max_total_risk_fraction":.05}
 inputs={"A":{**common,"portfolio_snapshot_id":"snapshot-1"},"B":{**common,"portfolio_snapshot_id":"snapshot-2"}}
 result=apply_portfolio_risk_budget_review(portfolio_review=portfolio,risk_inputs=inputs,as_of=t)
 assert result["portfolio_snapshot_consistency"]=="BLOCKED"
 assert {row["status"] for row in result["risk_review_results"]}=={"BLOCKED"}
 assert {code for row in result["risk_review_results"] for code in row["reason_codes"]}=={"PORTFOLIO_RISK_SNAPSHOT_INCONSISTENT"}


def test_stale_account_risk_snapshot_is_rejected():
 t="2026-11-30T12:00:00Z"
 inputs={"XAUUSD":{"as_of":t,"portfolio_snapshot_id":"snapshot-1","account_scope":"broker/server/account-1",
  "source":"account-source","observed_at":"2026-11-30T11:00:00Z","max_snapshot_age_seconds":120,
  "equity":1000,"open_risk":0,"proposed_risk":5,"max_risk_fraction":.02,"max_total_risk_fraction":.05}}
 result=apply_portfolio_risk_budget_review(portfolio_review=review(),risk_inputs=inputs,as_of=t)
 assert result["risk_review_results"][0]["status"]=="BLOCKED"
 assert "PORTFOLIO_SNAPSHOT_IDENTITY_OR_TIME_INVALID" in result["risk_review_results"][0]["reason_codes"]


def test_invalid_shared_snapshot_numbers_do_not_claim_snapshot_consistency():
 t="2026-11-30T12:00:00Z"
 inputs={"XAUUSD":{"as_of":t,"portfolio_snapshot_id":"snapshot-1","account_scope":"broker/server/account-1",
  "source":"account-source","observed_at":t,"max_snapshot_age_seconds":120,"equity":"NaN","open_risk":0,
  "proposed_risk":5,"max_risk_fraction":.02,"max_total_risk_fraction":.05}}
 result=apply_portfolio_risk_budget_review(portfolio_review=review(),risk_inputs=inputs,as_of=t)
 assert result["portfolio_snapshot_consistency"]=="BLOCKED"
 assert result["risk_review_results"][0]["status"]=="BLOCKED"


def test_shortlist_reserves_projected_margin_across_candidates():
 t="2026-11-30T12:00:00Z"
 portfolio={"as_of":t,"selected":[{"instrument":"A","opportunity_id":"a"},{"instrument":"B","opportunity_id":"b"}]}
 common={"as_of":t,"portfolio_snapshot_id":"snapshot-1","account_scope":"broker/server/account-1","source":"broker-account-snapshot","observed_at":t,"max_snapshot_age_seconds":120,
  "equity":1000,"open_risk":0,"proposed_risk":5,"max_risk_fraction":.03,"max_total_risk_fraction":.05,"account_currency":"USD"}
 inputs={"A":dict(common),"B":dict(common)}
 policy={"minimum_free_margin_after":"30","minimum_margin_level_percent_after":None}
 def margin(symbol):
  return {"policy":policy,"review":{"status":"PASS_FOR_RISK_REVIEW","current_margin":"100","candidate_margin_requirement":"40","projected_margin_used":"140","free_margin_before":"100","projected_free_margin":"60","projected_margin_level_percent":"714.2857142857142857142857143","calculation_basis":"broker-estimate-v1","evidence_snapshot_id":"snapshot-1","evidence_source":"broker-margin-api"}}
 result=apply_portfolio_risk_budget_review(portfolio_review=portfolio,risk_inputs=inputs,as_of=t,margin_reviews={"A":margin("A"),"B":margin("B")})
 rows=result["risk_review_results"]
 assert [row["status"] for row in rows]==["PASS_FOR_RISK_REVIEW","BLOCKED"]
 assert rows[1]["aggregate_margin_review"]["projected_free_margin"]=="20"
 assert rows[1]["aggregate_margin_review"]["reason_codes"]==["AGGREGATE_PROJECTED_MARGIN_POLICY_BREACH"]
 assert result["portfolio_margin_consistency"]=="PASS"


def test_configured_margin_review_fails_closed_on_missing_candidate_evidence():
 t="2026-11-30T12:00:00Z"
 portfolio={"as_of":t,"selected":[{"instrument":"A","opportunity_id":"a"},{"instrument":"B","opportunity_id":"b"}]}
 common={"as_of":t,"portfolio_snapshot_id":"snapshot-1","account_scope":"broker/server/account-1","source":"broker-account-snapshot","observed_at":t,"max_snapshot_age_seconds":120,
  "equity":1000,"open_risk":0,"proposed_risk":5,"max_risk_fraction":.03,"max_total_risk_fraction":.05,"account_currency":"USD"}
 evidence={"policy":{"minimum_free_margin_after":"0","minimum_margin_level_percent_after":None},"review":{"status":"PASS_FOR_RISK_REVIEW","current_margin":"100","candidate_margin_requirement":"10","projected_margin_used":"110","free_margin_before":"100","projected_free_margin":"90","projected_margin_level_percent":"909.0909090909090909090909091","calculation_basis":"basis","evidence_snapshot_id":"snapshot-1","evidence_source":"source"}}
 result=apply_portfolio_risk_budget_review(portfolio_review=portfolio,risk_inputs={"A":dict(common),"B":dict(common)},as_of=t,margin_reviews={"A":evidence,"B":None})
 assert result["portfolio_margin_consistency"]=="BLOCKED"
 assert {r["status"] for r in result["risk_review_results"]}=={"BLOCKED"}


def test_shortlist_reserves_candidate_stop_risk_against_daily_loss_cap():
 t="2026-11-30T12:00:00Z"
 portfolio={"as_of":t,"selected":[{"instrument":"A","opportunity_id":"a"},{"instrument":"B","opportunity_id":"b"}]}
 common={"as_of":t,"portfolio_snapshot_id":"current-1","account_scope":"broker/server/account-1","source":"account-source","observed_at":t,"max_snapshot_age_seconds":120,
  "equity":950,"open_risk":0,"proposed_risk":30,"max_risk_fraction":.10,"max_total_risk_fraction":.20,"account_currency":"USD"}
 risk={"A":dict(common),"B":dict(common)}
 policy={"max_loss_fraction":"0.10","max_loss_amount":None}
 def daily():
  return {"policy":policy,"review":{"status":"PASS_DAILY_LOSS_REVIEW","baseline_equity":"1000","current_equity":"950","loss_amount":"50","loss_fraction":"0.05","baseline_snapshot_id":"session-open-1","current_snapshot_id":"current-1","session_date_utc":"2026-11-30"}}
 result=apply_portfolio_risk_budget_review(portfolio_review=portfolio,risk_inputs=risk,as_of=t,daily_loss_reviews={"A":daily(),"B":daily()})
 rows=result["risk_review_results"]
 assert [row["status"] for row in rows]==["PASS_FOR_RISK_REVIEW","BLOCKED"]
 assert rows[0]["aggregate_daily_loss_review"]["projected_daily_loss"]=="80"
 assert rows[1]["aggregate_daily_loss_review"]["projected_daily_loss"]=="110"
 assert rows[1]["reason_codes"]==["AGGREGATE_DAILY_LOSS_POLICY_BREACH"]
 assert result["portfolio_daily_loss_consistency"]=="PASS"


def test_configured_daily_loss_review_fails_closed_on_mixed_baselines():
 t="2026-11-30T12:00:00Z"
 portfolio={"as_of":t,"selected":[{"instrument":"A","opportunity_id":"a"},{"instrument":"B","opportunity_id":"b"}]}
 common={"as_of":t,"portfolio_snapshot_id":"current-1","account_scope":"broker/server/account-1","source":"account-source","observed_at":t,"max_snapshot_age_seconds":120,
  "equity":950,"open_risk":0,"proposed_risk":5,"max_risk_fraction":.10,"max_total_risk_fraction":.20,"account_currency":"USD"}
 policy={"max_loss_fraction":"0.10","max_loss_amount":None}
 def daily(baseline_id):
  return {"policy":policy,"review":{"status":"PASS_DAILY_LOSS_REVIEW","baseline_equity":"1000","current_equity":"950","loss_amount":"50","loss_fraction":"0.05","baseline_snapshot_id":baseline_id,"current_snapshot_id":"current-1","session_date_utc":"2026-11-30"}}
 result=apply_portfolio_risk_budget_review(portfolio_review=portfolio,risk_inputs={"A":dict(common),"B":dict(common)},as_of=t,daily_loss_reviews={"A":daily("open-1"),"B":daily("open-2")})
 assert result["portfolio_daily_loss_consistency"]=="BLOCKED"
 assert {r["status"] for r in result["risk_review_results"]}=={"BLOCKED"}

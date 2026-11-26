from market_intelligence.outcome_batch import evaluate_outcome_batch


def test_batch_records_and_isolates_failures(tmp_path):
    forecast_path = tmp_path / "f.json"
    bars_path = tmp_path / "bars.csv"
    forecast_path.write_text("fixture", encoding="utf-8")
    bars_path.write_text("time,close\n2026-11-24T13:00:00Z,20980\n2026-11-24T13:15:00Z,21005\n2026-11-24T13:30:00Z,21015\n2026-11-24T13:45:00Z,20995\n2026-11-24T14:00:00Z,21100\n", encoding="utf-8")
    jobs = [
        {"forecast_id":"nq-2026-11-24-open","bars_csv":str(bars_path),"evaluated_at":"2026-11-24T14:01:00Z"},
        {"forecast_id":"missing-id","bars_csv":str(bars_path),"evaluated_at":"2026-11-24T14:01:00Z"},
    ]
    # first forecast intentionally absent in ledger; both failures must be isolated, not raised.
    result = evaluate_outcome_batch(tmp_path / "ledger", jobs)
    assert result["job_count"] == 2
    assert result["recorded_count"] == 0
    assert result["failed_count"] == 2


def test_batch_rejects_duplicate_ids(tmp_path):
    jobs = [
        {"forecast_id":"same","bars_csv":"x.csv","evaluated_at":"2026-11-24T14:01:00Z"},
        {"forecast_id":"same","bars_csv":"x.csv","evaluated_at":"2026-11-24T14:01:00Z"},
    ]
    result = evaluate_outcome_batch(tmp_path, jobs)
    assert result["results"][1]["error"] == "duplicate forecast_id in batch"

def test_batch_isolates_unexpected_job_exception(monkeypatch, tmp_path):
    import market_intelligence.outcome_batch as module
    def explode(*args, **kwargs):
        raise RuntimeError("unexpected evaluator failure")
    monkeypatch.setattr(module, "evaluate_and_record_outcome", explode)
    csv = tmp_path / "bars.csv"
    csv.write_text("time,close\\n2026-11-24T13:00:00Z,1\\n", encoding="utf-8")
    result = evaluate_outcome_batch(tmp_path / "ledger", [
        {"forecast_id":"one","bars_csv":str(csv),"evaluated_at":"2026-11-24T14:01:00Z"},
        {"forecast_id":"two","bars_csv":str(csv),"evaluated_at":"2026-11-24T14:01:00Z"},
    ])
    assert result["failed_count"] == 2
    assert all(item["status"] == "FAILED" for item in result["results"])
    assert "RuntimeError" in result["results"][0]["error"]
    assert result["job_count"] == 2

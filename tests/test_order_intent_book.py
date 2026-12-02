import json
from src.market_intelligence.offline_order_intent import create_intent, transition_intent
from src.market_intelligence.order_intent_book import compile_order_intent_book

def _draft(intent_id="a1", created="2026-12-01T10:00:00Z"):
    return create_intent(intent_id=intent_id, instrument="EURUSD", side="BUY",
        created_at=created, decision_id="d1", scenario_id="s1",
        order_type="LIMIT_REVIEW", quantity=0.1, limit_price=1.05)

def test_book_compiles_visible_intents_and_future_cutoff(tmp_path):
    (tmp_path / "a1.json").write_text(json.dumps(_draft()), encoding="utf-8")
    (tmp_path / "future.json").write_text(json.dumps(_draft("future", "2026-12-03T10:00:00Z")), encoding="utf-8")
    book = compile_order_intent_book(tmp_path, as_of="2026-12-02T10:00:00Z")
    assert book["status"] == "BOOK_READY"
    assert book["counts"]["visible"] == 1
    assert book["counts"]["future"] == 1
    assert book["queue"][0]["intent_id"] == "a1"
    assert book["order_submission_allowed"] if "order_submission_allowed" in book else book["broker_submission_allowed"] is False

def test_book_flags_tampered_intent_and_duplicate_keys(tmp_path):
    intent = _draft()
    intent["quantity"] = 9
    (tmp_path / "bad.json").write_text(json.dumps(intent), encoding="utf-8")
    (tmp_path / "malformed.json").write_text('{"a":1,"a":2}', encoding="utf-8")
    book = compile_order_intent_book(tmp_path, as_of="2026-12-02T10:00:00Z")
    assert book["status"] == "BLOCKED"
    assert book["counts"]["invalid"] == 1
    assert len(book["issues"]) == 2

def test_book_detects_expired_pending_review(tmp_path):
    intent = _draft()
    intent["expiry"] = "2026-12-01T11:00:00Z"
    # Recompute the immutable record hash to model a valid persisted intent.
    from src.market_intelligence.offline_order_intent import _hash
    intent["intent_hash"] = _hash({k:v for k,v in intent.items() if k != "intent_hash"})
    (tmp_path / "a1.json").write_text(json.dumps(intent), encoding="utf-8")
    book = compile_order_intent_book(tmp_path, as_of="2026-12-02T10:00:00Z")
    assert book["counts"]["expired_pending_review"] == 1
    assert any(x["action"] == "CANCEL_OR_REASSESS_EXPIRED_INTENTS" for x in book["next_actions"])

def test_missing_directory_is_empty(tmp_path):
    book = compile_order_intent_book(tmp_path / "absent", as_of="2026-12-02T10:00:00Z")
    assert book["status"] == "EMPTY" and book["counts"]["visible"] == 0

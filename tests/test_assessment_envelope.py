from market_intelligence.assessment_envelope import build_assessment_envelope


def test_envelope_uses_graph_nodes_as_evidence_refs():
    context = {"instrument": "XAUUSD", "as_of": "2026-11-25T12:00:00Z",
               "scenarios": [], "evidence_graph": {"nodes": [
                   {"node_id": "n1", "available_at": "2026-11-25T11:00:00Z"}]}}
    briefing = {"instrument": "XAUUSD", "as_of": context["as_of"]}
    envelope = build_assessment_envelope(context, briefing)
    assert envelope["evidence_refs"] == [{"ref_id": "n1", "available_at": "2026-11-25T11:00:00Z"}]


def test_envelope_rejects_identity_mismatch():
    context = {"instrument": "XAUUSD", "as_of": "2026-11-25T12:00:00Z",
               "scenarios": [], "evidence_graph": {"nodes": []}}
    briefing = {"instrument": "NAS100", "as_of": context["as_of"]}
    try:
        build_assessment_envelope(context, briefing)
    except ValueError:
        return
    assert False, "expected mismatch rejection"


def test_envelope_requires_timestamped_nodes():
    context = {"instrument": "XAUUSD", "as_of": "2026-11-25T12:00:00Z",
               "scenarios": [], "evidence_graph": {"nodes": [{"node_id": "n1"}]}}
    briefing = {"instrument": "XAUUSD", "as_of": context["as_of"]}
    try:
        build_assessment_envelope(context, briefing)
    except ValueError:
        return
    assert False, "expected node timestamp rejection"

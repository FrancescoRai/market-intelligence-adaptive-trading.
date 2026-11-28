def test_legacy_runtime_shadow_entrypoint_delegates_to_canonical_runner(monkeypatch):
    from market_intelligence import runtime_shadow_cli
    captured={}
    def fake_main(argv=None):
        captured["argv"]=argv
        return 2
    monkeypatch.setattr("market_intelligence.runtime_shadow_runner_cli.main",fake_main)
    assert runtime_shadow_cli.main(["--symbol","EURUSD","--invoke-local-model"])==2
    assert captured["argv"]==["--symbol","EURUSD","--invoke-local-model"]

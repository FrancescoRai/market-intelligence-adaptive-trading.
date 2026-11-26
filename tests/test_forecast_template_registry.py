import pytest
from market_intelligence.forecast_template_registry import validate_template, load_registry, resolve_template

T={"model_version":"m1","timeframe":"M15","horizon_minutes":60,"statement":"test","trigger":"condition","invalidation":"invalid","evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"M15","field":"close","operator":"gt","threshold":1}}
def test_template_validation():
    assert validate_template(T)["model_version"]=="m1"
def test_rejects_missing_fields():
    with pytest.raises(ValueError): validate_template({"model_version":"x"})
def test_registry_resolution(tmp_path):
    p=tmp_path/"r.json"; p.write_text(__import__("json").dumps({"schema_version":"forecast-template-registry/0.1.0","templates":[{"template_id":"gold-m15","instrument":"XAUUSD","template":T}]}))
    r=load_registry(p); assert resolve_template(r,"gold-m15",instrument="XAUUSD",timeframe="M15")["timeframe"]=="M15"
    with pytest.raises(ValueError): resolve_template(r,"gold-m15",instrument="NAS100")

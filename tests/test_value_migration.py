import pandas as pd
import pytest
from market_intelligence.value_migration import measure_value_migration


def _profiles():
    rows=[]
    for pid,date,available,poc,val,vah in [("p1","2026-01-01","2026-01-02T00:00:00Z",100,98,102),("p2","2026-01-02","2026-01-03T00:00:00Z",104,101,105)]:
        for center in [98,100,102,104,106]:
            rows.append({"profile_id":pid,"instrument":"X","session_name":"RTH","session_date":date,"metric_namespace":"TPO","price_low":center-1,"price_high":center+1,"price_center":center,"in_value_area":val<=center<=vah,"is_poc":center==poc,"available_at":available})
    return pd.DataFrame(rows)


def test_reports_upward_poc_migration():
    out=measure_value_migration(_profiles(),as_of="2026-01-04T00:00:00Z")
    assert len(out)==1 and out.iloc[0]["poc_migration"]=="UP"
    assert out.iloc[0]["poc_delta"]==4


def test_causal_cutoff_excludes_later_profiles():
    out=measure_value_migration(_profiles(),as_of="2026-01-02T12:00:00Z")
    assert out.empty


def test_missing_available_at_rejected():
    with pytest.raises(ValueError): measure_value_migration(_profiles().drop(columns=["available_at"]),as_of="2026-01-04T00:00:00Z")


def test_duplicate_session_profiles_are_not_assumed():
    data=_profiles()
    data.loc[data.profile_id=="p2","metric_namespace"]="VOLUME"
    out=measure_value_migration(data,as_of="2026-01-04T00:00:00Z")
    assert out.empty

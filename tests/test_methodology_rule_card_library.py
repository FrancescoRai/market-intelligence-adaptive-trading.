import pytest
from market_intelligence.methodology_rule_card_library import persist_rule_card,retrieve_rule_cards

def card():
 return {"card_id":"crt-example-v1","methodology":"CRT","title":"Example card","source_document":"doc.pdf","source_sha256":"abc123","source_location":"page 7","definition":"Reviewed source text paraphrase","conditions":["condition A"],"invalidation":["condition B"],"limitations":["limited source"] ,"review_status":"REVIEWED","tags":["range","intraday"],"data_requirements":["OHLC"]}

def test_immutable_persistence_and_retrieval(tmp_path):
 persist_rule_card(tmp_path,card())
 out=retrieve_rule_cards(tmp_path,methodology="CRT",tags=("range",),reviewed_only=True)
 assert out["count"]==1 and out["cards"][0]["review_status"]=="REVIEWED"
 with pytest.raises(FileExistsError): persist_rule_card(tmp_path,dict(card(),title="different"))

def test_tag_filter(tmp_path):
 persist_rule_card(tmp_path,card())
 assert retrieve_rule_cards(tmp_path,tags=("macro",))["count"]==0

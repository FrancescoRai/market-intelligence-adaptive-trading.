import hashlib,json
from market_intelligence.local_review_history import load_prior_local_reviews

def put(root,as_of,*,instrument='XAUUSD',status='RESPONSE_RECEIVED',hypothesis='bullish'):
    analysis={'primary_hypothesis':hypothesis,'observed_facts':['fact'],'alternative_hypotheses':[],'uncertainties':[],'missing_data':[],'no_trade_conditions':[]}
    packet={'as_of':as_of,'instrument':instrument,'local_reasoner_result':{'status':status,'analysis':analysis,'validation':{'status':'VALIDATED_REVIEW_ONLY'}}}
    digest=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    packet['packet_hash']=digest
    (root/(digest+'.json')).write_text(json.dumps(packet),encoding='utf-8')

def test_history_returns_only_prior_validated_reviews_for_same_instrument(tmp_path):
    put(tmp_path,'2026-12-01T10:00:00Z')
    put(tmp_path,'2026-12-02T10:00:00Z',hypothesis='same cutoff excluded')
    put(tmp_path,'2026-11-30T10:00:00Z',instrument='NAS100')
    put(tmp_path,'2026-11-29T10:00:00Z',status='RESPONSE_REJECTED')
    result=load_prior_local_reviews(tmp_path,instrument='XAUUSD',as_of='2026-12-02T10:00:00Z')
    assert result['review_count']==1
    assert result['reviews'][0]['primary_hypothesis']=='bullish'
    assert result['learning_enabled'] is False

def test_history_ignores_tampered_packet(tmp_path):
    put(tmp_path,'2026-12-01T10:00:00Z')
    path=next(tmp_path.glob('*.json'))
    packet=json.loads(path.read_text());packet['instrument']='NAS100';path.write_text(json.dumps(packet))
    assert load_prior_local_reviews(tmp_path,instrument='XAUUSD',as_of='2026-12-02T10:00:00Z')['review_count']==0

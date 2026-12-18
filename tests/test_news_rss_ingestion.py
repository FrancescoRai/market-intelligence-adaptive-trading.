import json
import socket
from datetime import datetime, timezone
import pytest
from market_intelligence import news_rss_ingestion as news

RSS=b'''<rss version="2.0"><channel><item><guid>n1</guid><title>Fed update</title><link>/story/1</link><pubDate>Wed, 02 Dec 2026 15:00:00 GMT</pubDate><description>Rates outlook</description></item></channel></rss>'''
ATOM=b'''<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>a1</id><title>Options notice</title><link href="/story/2"/><updated>2026-12-02T15:00:00Z</updated><summary>Expiry context</summary></entry></feed>'''

def test_rss_and_atom_keep_source_time_distinct_from_first_seen():
    seen=datetime(2026,12,2,16,tzinfo=timezone.utc)
    rss=news.parse_feed(RSS,feed_id="fed",publisher="Fed",url="https://example.org/rss",first_seen_at=seen)[0]
    atom=news.parse_feed(ATOM,feed_id="opt",publisher="Exchange",url="https://example.org/feed",first_seen_at=seen)[0]
    assert rss["url"]=="https://example.org/story/1" and rss["available_at"]=="2026-12-02T16:00:00Z"
    assert rss["published_at"]=="2026-12-02T15:00:00Z" and len(rss["content_hash"])==64
    assert atom["url"]=="https://example.org/story/2" and atom["guid"]=="a1"

def test_fetch_persists_content_addressed_snapshot_and_blocks_private_hosts(tmp_path,monkeypatch):
    monkeypatch.setattr(news.socket,"getaddrinfo",lambda *a,**k:[(None,None,None,None,("93.184.216.34",443))])
    class Response:
        def geturl(self): return "https://example.org/rss"
        def read(self,n): return RSS
        def __enter__(self): return self
        def __exit__(self,*a): pass
    class Opener:
        request=None
        def open(self,request,*a,**k): self.request=request; return Response()
    opener=Opener()
    monkeypatch.setattr(news.urllib.request,"build_opener",lambda *a:opener)
    snap=news.fetch_feed({"feed_id":"test","publisher":"Example","url":"https://example.org/rss"},first_seen_at=datetime(2026,12,2,16,tzinfo=timezone.utc))
    assert "application/rss+xml" in opener.request.get_header("Accept")
    path=news.persist_snapshot(snap,tmp_path)
    assert path.exists() and news.persist_snapshot(snap,tmp_path)==path
    assert json.loads(path.read_text())["records"][0]["availability_basis"]=="SYSTEM_FIRST_SEEN"
    visible=news.load_news_evidence(tmp_path,as_of="2026-12-02T16:30:00Z",instrument="XAUUSD")
    future=news.load_news_evidence(tmp_path,as_of="2026-12-02T15:30:00Z",instrument="XAUUSD")
    assert visible["item_count"]==1 and future["excluded_future"]==1
    assert visible["items"][0]["published_at"]<visible["items"][0]["available_at"]
    assert visible["items"][0]["evidence_id"]=="NEWS-"+visible["items"][0]["story_id"]
    monkeypatch.setattr(news.socket,"getaddrinfo",lambda *a,**k:[(None,None,None,None,("127.0.0.1",443))])
    with pytest.raises(news.NewsFeedError,match="non-public"):
        news.fetch_feed({"feed_id":"bad","publisher":"Local","url":"https://localhost/feed"})

def test_persist_identical_feed_payload_is_idempotent_and_preserves_first_seen(tmp_path):
    first=news.parse_feed(RSS,feed_id="fed",publisher="Fed",url="https://example.org/rss",
        first_seen_at=datetime(2026,12,2,16,tzinfo=timezone.utc))
    second=news.parse_feed(RSS,feed_id="fed",publisher="Fed",url="https://example.org/rss",
        first_seen_at=datetime(2026,12,2,17,tzinfo=timezone.utc))
    def snapshot(records,retrieved):
        value={"schema_version":news.SCHEMA,"feed_id":"fed","publisher":"Fed","source_url":"https://example.org/rss",
            "retrieved_at":retrieved,"raw_payload_sha256":"a"*64,"record_count":len(records),"records":records,
            "instrument_scope":[],"topic_scope":[],"limitations":[],"execution_authorized":False,
            "order_submission_allowed":False,"live_trading_enabled":False}
        value["snapshot_hash"]=news.hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
        return value
    one=snapshot(first,"2026-12-02T16:00:00Z")
    two=snapshot(second,"2026-12-02T17:00:00Z")
    path=news.persist_snapshot(one,tmp_path)
    assert news.persist_snapshot(two,tmp_path)==path
    saved=json.loads(path.read_text())
    assert saved["records"][0]["available_at"]=="2026-12-02T16:00:00Z"

def test_persist_identical_bytes_with_changed_scope_remains_a_conflict(tmp_path):
    records=news.parse_feed(RSS,feed_id="fed",publisher="Fed",url="https://example.org/rss",
        first_seen_at=datetime(2026,12,2,16,tzinfo=timezone.utc))
    snapshot={"schema_version":news.SCHEMA,"feed_id":"fed","publisher":"Fed","source_url":"https://example.org/rss",
        "retrieved_at":"2026-12-02T16:00:00Z","raw_payload_sha256":"b"*64,"record_count":len(records),"records":records,
        "instrument_scope":[],"topic_scope":[],"limitations":[],"execution_authorized":False,
        "order_submission_allowed":False,"live_trading_enabled":False}
    snapshot["snapshot_hash"]=news.hashlib.sha256(json.dumps(snapshot,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    news.persist_snapshot(snapshot,tmp_path)
    changed={**snapshot,"topic_scope":["different"]}
    changed["snapshot_hash"]=news.hashlib.sha256(json.dumps({k:v for k,v in changed.items() if k!="snapshot_hash"},sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    with pytest.raises(news.NewsFeedError,match="collision"):
        news.persist_snapshot(changed,tmp_path)

def test_loader_deduplicates_unchanged_story_across_feed_snapshots(tmp_path,monkeypatch):
    monkeypatch.setattr(news.socket,"getaddrinfo",lambda *a,**k:[(None,None,None,None,("93.184.216.34",443))])
    payloads=[RSS,RSS+b" "]
    class Response:
        def __init__(self,body): self.body=body
        def geturl(self): return "https://example.org/rss"
        def read(self,n): return self.body
        def __enter__(self): return self
        def __exit__(self,*a): pass
    class Opener:
        def open(self,*a,**k): return Response(payloads.pop(0))
    monkeypatch.setattr(news.urllib.request,"build_opener",lambda *a:Opener())
    feed={"feed_id":"test","publisher":"Example","url":"https://example.org/rss"}
    first=news.fetch_feed(feed,first_seen_at=datetime(2026,12,2,16,tzinfo=timezone.utc));news.persist_snapshot(first,tmp_path)
    second=news.fetch_feed(feed,first_seen_at=datetime(2026,12,2,17,tzinfo=timezone.utc));news.persist_snapshot(second,tmp_path)
    result=news.load_news_evidence(tmp_path,as_of="2026-12-02T18:00:00Z",instrument="XAUUSD")
    assert result["item_count"]==1
    assert result["items"][0]["available_at"]=="2026-12-02T16:00:00Z"

def test_parser_rejects_dtd_bad_xml_and_unsafe_feed_ids():
    with pytest.raises(news.NewsFeedError,match="DTD"):
        news.parse_feed(b'<!DOCTYPE x [<!ENTITY a "x">]><rss/>',feed_id="x",publisher="x",url="https://example.org",first_seen_at=datetime.now(timezone.utc))
    with pytest.raises(news.NewsFeedError,match="XML"):
        news.parse_feed(b'<rss',feed_id="x",publisher="x",url="https://example.org",first_seen_at=datetime.now(timezone.utc))
    with pytest.raises(news.NewsFeedError,match="path"):
        news.fetch_feed({"feed_id":"../escape","publisher":"x","url":"https://example.org/rss"})

def test_http_denial_is_reported_without_hiding_provider_status(monkeypatch):
    monkeypatch.setattr(news.socket,"getaddrinfo",lambda *a,**k:[(None,None,None,None,("93.184.216.34",443))])
    class Opener:
        def open(self,*a,**k): raise news.urllib.error.HTTPError("https://example.org/rss",403,"Forbidden",{},None)
    monkeypatch.setattr(news.urllib.request,"build_opener",lambda *a:Opener())
    with pytest.raises(news.NewsFeedError,match="HTTP 403"):
        news.fetch_feed({"feed_id":"test","publisher":"Example","url":"https://example.org/rss"})

def test_news_rss_cli_is_registered_and_persists_mocked_feed(tmp_path,monkeypatch,capsys):
    from market_intelligence.cli import build_parser
    cfg=tmp_path/"feeds.json";cfg.write_text(json.dumps([{"feed_id":"fed","publisher":"Fed","url":"https://example.org/rss"}]))
    snap={"schema_version":news.SCHEMA,"feed_id":"fed","record_count":1,"raw_payload_sha256":"a"*64}
    monkeypatch.setattr(news,"fetch_feed",lambda *a,**k:snap)
    monkeypatch.setattr(news,"persist_snapshot",lambda *a:str(tmp_path/"saved.json"))
    args=build_parser().parse_args(["news-rss-ingest","--feed-config-json",str(cfg),"--output-dir",str(tmp_path)])
    assert args.func(args)==0
    assert json.loads(capsys.readouterr().out)["feeds"][0]["status"]=="SNAPSHOT_PERSISTED"

def test_news_rss_cli_rejects_duplicate_config_keys(tmp_path,capsys):
    from market_intelligence.cli import build_parser
    cfg=tmp_path/"feeds.json";cfg.write_text('[{"feed_id":"a","feed_id":"b","publisher":"p","url":"https://example.org/rss"}]')
    args=build_parser().parse_args(["news-rss-ingest","--feed-config-json",str(cfg),"--output-dir",str(tmp_path)])
    assert args.func(args)==2
    assert "duplicate JSON key" in capsys.readouterr().err

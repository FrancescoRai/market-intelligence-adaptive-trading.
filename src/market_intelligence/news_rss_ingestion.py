"""Bounded RSS/Atom ingestion with first-seen timestamps and raw-source hashes."""
from __future__ import annotations
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib, json, socket, ipaddress
from pathlib import Path
import urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
import re

MAX_BYTES=2*1024*1024
SCHEMA="news-feed-snapshot/0.1.0"

class NewsFeedError(ValueError): pass

def _utc(value):
    if not isinstance(value,datetime) or value.tzinfo is None or value.utcoffset() is None: raise NewsFeedError("timestamp must be timezone-aware")
    return value.astimezone(timezone.utc).isoformat().replace("+00:00","Z")

def _safe_url(url):
    parsed=urllib.parse.urlparse(url)
    if parsed.scheme!="https" or not parsed.hostname or parsed.username or parsed.password: raise NewsFeedError("feed URL must be HTTPS without embedded credentials")
    try: addresses={x[4][0] for x in socket.getaddrinfo(parsed.hostname,None)}
    except OSError as exc: raise NewsFeedError("feed host DNS resolution failed") from exc
    if not addresses or any(not ipaddress.ip_address(x).is_global for x in addresses): raise NewsFeedError("feed host resolves to a non-public address")
    return parsed

def _text(node, names):
    for name in names:
        value=node.find(name)
        if value is not None:
            text=" ".join("".join(value.itertext()).split())
            if text: return text[:8000]
    return None

def _atom_link(node, base_url):
    for value in node.findall("{http://www.w3.org/2005/Atom}link"):
        href=value.attrib.get("href")
        if href and value.attrib.get("rel","alternate")=="alternate":
            return urllib.parse.urljoin(base_url,href)
    return None

def _parse_time(value):
    if not value: return None
    try: return _utc(parsedate_to_datetime(value))
    except (TypeError,ValueError,OverflowError):
        try:
            parsed=datetime.fromisoformat(value.replace("Z","+00:00"));return _utc(parsed)
        except (ValueError,NewsFeedError): return None

def parse_feed(raw, *, feed_id, publisher, url, first_seen_at):
    first_seen=_utc(first_seen_at)
    if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper(): raise NewsFeedError("DTD/entity declarations are not accepted")
    try: root=ET.fromstring(raw)
    except ET.ParseError as exc: raise NewsFeedError("invalid RSS/Atom XML") from exc
    records=[]
    nodes=root.findall("./channel/item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
    for index,node in enumerate(nodes):
        guid=_text(node,["guid","id","{http://www.w3.org/2005/Atom}id"]) or _text(node,["link"]) or _atom_link(node,url) or f"row-{index}"
        link=_text(node,["link"]) or _atom_link(node,url)
        if link and not urllib.parse.urlparse(link).scheme: link=urllib.parse.urljoin(url,link)
        title=_text(node,["title","{http://www.w3.org/2005/Atom}title"])
        summary=_text(node,["description","summary","{http://www.w3.org/2005/Atom}summary","{http://www.w3.org/2005/Atom}content"])
        published=_parse_time(_text(node,["pubDate","published","updated","{http://www.w3.org/2005/Atom}published","{http://www.w3.org/2005/Atom}updated"]))
        if not title: continue
        record={"feed_id":feed_id,"publisher":publisher,"guid":guid,"title":title,"summary":summary,
            "url":link,"published_at":published,"first_seen_at":first_seen,"available_at":first_seen,
            "availability_basis":"SYSTEM_FIRST_SEEN","source_url":url}
        identity={k:record[k] for k in ("feed_id","guid","title","summary","url","published_at")}
        record["story_id"]=hashlib.sha256(json.dumps(identity,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
        record["content_hash"]=hashlib.sha256(json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
        records.append(record)
    return records

def fetch_feed(feed, *, first_seen_at=None, timeout=10):
    if not isinstance(feed,dict) or not all(isinstance(feed.get(k),str) and feed[k].strip() for k in ("feed_id","publisher","url")): raise NewsFeedError("feed config requires feed_id, publisher and url")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}",feed["feed_id"]): raise NewsFeedError("feed_id contains unsafe path characters")
    parsed=_safe_url(feed["url"])
    request=urllib.request.Request(feed["url"],headers={
        "User-Agent":"MIATS-research/0.1 (read-only RSS; contact configured operator)",
        "Accept":"application/rss+xml, application/atom+xml, application/xml;q=0.9, text/xml;q=0.8, */*;q=0.5",
    })
    try:
        opener=urllib.request.build_opener(_SameHostRedirectHandler(parsed.hostname))
        with opener.open(request,timeout=timeout) as response:
            final=urllib.parse.urlparse(response.geturl())
            if final.scheme!="https" or final.hostname!=parsed.hostname: raise NewsFeedError("feed redirect left the configured HTTPS host")
            raw=response.read(MAX_BYTES+1)
    except urllib.error.HTTPError as exc:
        raise NewsFeedError(f"feed retrieval failed (HTTP {exc.code})") from exc
    except (OSError,urllib.error.URLError) as exc: raise NewsFeedError("feed retrieval failed") from exc
    if len(raw)>MAX_BYTES: raise NewsFeedError("feed response exceeds size limit")
    first_seen=first_seen_at or datetime.now(timezone.utc)
    records=parse_feed(raw,feed_id=feed["feed_id"],publisher=feed["publisher"],url=feed["url"],first_seen_at=first_seen)
    snapshot={"schema_version":SCHEMA,"feed_id":feed["feed_id"],"publisher":feed["publisher"],"source_url":feed["url"],
        "retrieved_at":_utc(first_seen),"raw_payload_sha256":hashlib.sha256(raw).hexdigest(),"record_count":len(records),"records":records,
        "instrument_scope":feed.get("instruments",[]),"topic_scope":feed.get("topics",[]),
        "limitations":["Publisher timestamp is retained as declared and does not establish system availability.","RSS headlines are unverified claims until reviewed against primary sources.","No sentiment, causal impact, trade signal, or execution permission is inferred."],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    snapshot["snapshot_hash"]=hashlib.sha256(json.dumps(snapshot,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return snapshot

def _snapshot_content_identity(snapshot):
    rows=[]
    for row in snapshot.get("records",[]):
        rows.append({key:value for key,value in row.items()
            if key not in {"first_seen_at","available_at","availability_basis","content_hash"}})
    return {key:snapshot.get(key) for key in
        ("schema_version","feed_id","publisher","source_url","raw_payload_sha256","instrument_scope","topic_scope")} | {"records":rows}

def persist_snapshot(snapshot, directory):
    if not isinstance(snapshot,dict) or snapshot.get("schema_version")!=SCHEMA: raise NewsFeedError("invalid feed snapshot")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}",str(snapshot.get("feed_id",""))): raise NewsFeedError("feed_id contains unsafe path characters")
    body={k:v for k,v in snapshot.items() if k!="snapshot_hash"}
    expected=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    if snapshot.get("snapshot_hash")!=expected: raise NewsFeedError("snapshot hash mismatch")
    target=Path(directory).expanduser()/snapshot["feed_id"];target.mkdir(parents=True,exist_ok=True)
    key=snapshot["raw_payload_sha256"];path=target/(key+".json")
    encoded=json.dumps(snapshot,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+"\n"
    if path.exists():
        try:
            existing=json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(existing,dict):
                raise NewsFeedError("existing news snapshot is not an object")
            existing_body={k:v for k,v in existing.items() if k!="snapshot_hash"}
            existing_digest=hashlib.sha256(json.dumps(existing_body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
        except NewsFeedError:
            raise
        except (OSError,ValueError,TypeError,json.JSONDecodeError) as exc:
            raise NewsFeedError("existing news snapshot is unreadable") from exc
        if (existing.get("schema_version")!=SCHEMA or existing.get("snapshot_hash")!=existing_digest
                or path.stem!=existing.get("raw_payload_sha256")):
            raise NewsFeedError("existing news snapshot integrity failure")
        # Same feed bytes can recur for many polls. Preserve the earliest
        # validated first-seen snapshot instead of treating its new retrieval
        # timestamp as a conflicting immutable record.
        if _snapshot_content_identity(existing)!=_snapshot_content_identity(snapshot):
            raise NewsFeedError("immutable news snapshot collision")
        return path
    if not path.exists():
        temp=path.with_suffix(".tmp");temp.write_text(encoded,encoding="utf-8");temp.replace(path)
    return path

def load_news_evidence(root, *, as_of, instrument, limit=100):
    try: cutoff=_utc(datetime.fromisoformat(as_of.replace("Z","+00:00")))
    except (AttributeError,TypeError,ValueError) as exc: raise NewsFeedError("as_of must be timezone-aware ISO timestamp") from exc
    items=[];issues=[];excluded_future=0
    base=Path(root).expanduser()
    if not base.exists(): return {"schema_version":"news-evidence-view/0.1.0","status":"NOT_CONFIGURED","as_of":as_of,"items":[],"issues":[],"excluded_future":0,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    for path in sorted(base.glob("*/*.json")):
        try:
            snapshot=json.loads(path.read_text(encoding="utf-8"),parse_constant=lambda x: (_ for _ in ()).throw(ValueError("invalid JSON constant")))
            body={k:v for k,v in snapshot.items() if k!="snapshot_hash"}
            expected=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
            if snapshot.get("schema_version")!=SCHEMA or snapshot.get("snapshot_hash")!=expected or path.stem!=snapshot.get("raw_payload_sha256"):
                raise NewsFeedError("snapshot integrity mismatch")
            if not isinstance(snapshot.get("records"),list): raise NewsFeedError("snapshot records invalid")
            for record in snapshot["records"]:
                available=_utc(datetime.fromisoformat(record["available_at"].replace("Z","+00:00")))
                if available>cutoff: excluded_future+=1; continue
                scope=snapshot.get("instrument_scope",[])
                if scope and instrument.upper() not in {str(x).upper() for x in scope}: continue
                unsigned={k:v for k,v in record.items() if k!="content_hash"}
                digest=hashlib.sha256(json.dumps(unsigned,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
                if record.get("content_hash")!=digest or record.get("available_at")!=record.get("first_seen_at"):
                    raise NewsFeedError("news record integrity/availability mismatch")
                # Stable citation key for local analysts; the story record and
                # snapshot digest remain the provenance authority.
                items.append({**record,"evidence_id":"NEWS-"+record["story_id"],
                    "instrument_scope":scope,"topic_scope":snapshot.get("topic_scope",[]),"snapshot_hash":expected})
        except (OSError,ValueError,TypeError,KeyError,json.JSONDecodeError) as exc:
            issues.append({"file":path.name,"reason":type(exc).__name__})
    deduplicated={}
    for item in items:
        prior=deduplicated.get(item["story_id"])
        if prior is None or item["available_at"]<prior["available_at"]: deduplicated[item["story_id"]]=item
    items=list(deduplicated.values())
    items.sort(key=lambda x:(x.get("available_at", ""),x.get("story_id", "")),reverse=True)
    return {"schema_version":"news-evidence-view/0.1.0","status":"AVAILABLE" if items else "EMPTY","as_of":as_of,"instrument":instrument.upper(),"items":items[:limit],"item_count":min(len(items),limit),"excluded_future":excluded_future,"issues":issues,"interpretation":"UNVERIFIED_NEWS_CLAIMS_FOR_HUMAN_OR_LOCAL_AI_REVIEW","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}

class _SameHostRedirectHandler(urllib.request.HTTPRedirectHandler):
    def __init__(self, expected_host): self.expected_host=expected_host
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target=_safe_url(newurl)
        if target.hostname!=self.expected_host: raise NewsFeedError("feed redirect left the configured HTTPS host")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

"""Build a read-only structured research feedback packet from supplied artifacts."""
import hashlib,json
SCHEMA="research-feedback-packet/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def build_feedback_packet(*,decision,outcome,methodology_attribution,error_labels,as_of):
 packet={"schema_version":SCHEMA,"as_of":as_of,"decision":decision,"outcome":outcome,"methodology_attribution":methodology_attribution,"error_labels":error_labels,"purpose":"RESEARCH_REVIEW_ONLY","limitations":["Packet compilation is not model training or causal learning.","All supplied artifacts require upstream provenance and cutoff validation."]}
 packet["packet_hash"]=_hash(packet);return packet

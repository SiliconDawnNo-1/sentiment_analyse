from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

@dataclass(slots=True)
class Engagement:
    likes: float
    comments: float
    shares: float
    collects: float
    replies: float

@dataclass(slots=True)
class EvidenceDocument:

    platform: str
    source_table: str
    mysql_primary_key: int
    content: str
    published_at: datetime
    engagement: dict[str, float] = field(default_factory=dict)
    hotness_score: float = 0.0

    url: str = ""
    title: str = ""
    source_name: str = ""

    @property
    def doc_id(self) -> str:
        return f"{self.platform}:{self.source_table}:{self.mysql_primary_key}"

@dataclass(slots=True)
class RetrievalMeta:
    matched_queries: list[str] = field(default_factory=list)
    channel_scores: dict[str, float] = field(default_factory=dict)

@dataclass(slots=True)
class EvidenceRecord:
    document: EvidenceDocument
    retrieval: RetrievalMeta = field(default_factory=RetrievalMeta)

    @property
    def id(self) -> str:
        return self.document.doc_id

@dataclass(slots=True)
class EvidenceContext:
    retrieval_text: str = ""
    evidence_text: str = ""

def build_evidence_context(
        retrieval_text: str,
        records: list[EvidenceRecord],
        max_rendered: int,
) -> EvidenceContext:
    return EvidenceContext(
        retrieval_text=retrieval_text,
        evidence_text="\n\n".join(
            _render_evidence_records(records[:max_rendered])
        ),
    )

def _render_evidence_records(records: list[EvidenceRecord]) -> list[str]:
    return [
        _render_evidence_record(record, evidence_number)
        for evidence_number, record in enumerate(records, start=1)
    ]

def _render_evidence_record(record: EvidenceRecord, evidence_number: int) -> str:
    document = record.document
    fields = (
        ("平台/检索提供方", document.platform),
        ("来源表/工具", document.source_table),
        ("命中查询", " / ".join(record.retrieval.matched_queries)),
        ("内容", _truncate_content(document.content)),
        ("发布时间/抓取时间", document.published_at),
        ("热度分", document.hotness_score),
        ("互动数据", _render_engagement(document.engagement))
    )
    lines = [f"[证据 {evidence_number}]"]
    lines.extend(f"{label}: {value}" for label, value in fields if value)
    return "\n".join(lines)

def _truncate_content(content: str, max_length: int = 3000) -> str:
    if len(content) <= max_length:
        return content
    return content[:max_length] + "..."

def _render_engagement(engagement: dict[str, Any]) -> str:
    values = (
        ("点赞", engagement.get('likes')),
        ("评论", engagement.get('comments')),
        ("转发", engagement.get('shares')),
        ("收藏", engagement.get('collects')),
        ("回复", engagement.get('replies')),
    )
    return " / ".join(f"{label} {value}" for label, value in values)

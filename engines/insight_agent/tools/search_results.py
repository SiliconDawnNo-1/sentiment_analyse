from dataclasses import dataclass, field
from typing import List
from engines.contracts.evidence import EvidenceDocument

@dataclass(slots=True)
class SearchResult:

    retrieval_channel: str
    retrieval_results: List[EvidenceDocument] = field(default_factory=list)

@dataclass(slots=True)
class SearchHit:

    retrieval_score: float
    retrieval_channel: str
    retrieval_document: EvidenceDocument

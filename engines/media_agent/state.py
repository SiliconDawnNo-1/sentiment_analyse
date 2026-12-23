from typing import NotRequired, TypedDict

from engines.contracts.evidence import EvidenceRecord
from engines.contracts.research_graph_state import ResearchGraphState, SectionState
from engines.media_agent.web_search.search_results import SearchTool

class MediaSectionState(SectionState):
    search_tool: NotRequired[SearchTool]
    search_keywords: NotRequired[list[str]]

class MediaAgentState(ResearchGraphState[MediaSectionState], total=False):
    section_evidence_records: NotRequired[list[list[EvidenceRecord]]]

    section_queries: NotRequired[list[str]]

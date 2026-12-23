import asyncio
from itertools import zip_longest
from typing import Any

from loguru import logger

from engines.common.research_graph_runtime import ResearchNode, ResearchRunContext
from engines.contracts.agent_roles import ROLE_INFOS
from engines.contracts.evidence import EvidenceRecord
from engines.media_agent.state import MediaAgentState, MediaSectionState
from engines.media_agent.web_search import MediaRetrievalService

class SearchNode(ResearchNode):

    def __init__(self, context: ResearchRunContext) -> None:
        super().__init__(context)
        self._retrieval_service = MediaRetrievalService()

    async def __call__(self, state: MediaAgentState) -> dict[str, Any]:
        role = state["role"]
        role_info = ROLE_INFOS[role]
        logger.info(f"【{role_info.agent_name}】网页检索执行节点开始执行")

        research_topic: str = state["query"]
        sections: list[MediaSectionState] = state["sections"]

        section_evidence_records: list[list[EvidenceRecord]] = []
        section_queries: list[str] = []

        for section in sections:
            tool = section["search_tool"]
            keywords = section["search_keywords"]
            full_query_list = [f"{research_topic} {kw}".strip() for kw in keywords]

            query_tasks = [
                self._retrieval_service.retrieve_evidence(tool_name=tool, query=full_q)
                for full_q in full_query_list
            ]
            per_query_evidence_list: list[list[EvidenceRecord]] = await asyncio.gather(*query_tasks)

            chapter_final_evidences = _merge_query_results(per_query_evidence_list)

            chapter_query_log = "\n".join(f"[{tool}] {full_q}" for full_q in full_query_list)

            section_evidence_records.append(chapter_final_evidences)
            section_queries.append(chapter_query_log)

        logger.info(f"【{role_info.agent_name}】网页检索全部章节执行完成")
        return {
            "section_evidence_records": section_evidence_records,
            "section_queries": section_queries
        }

def _merge_query_results(query_results: list[list[EvidenceRecord]]) -> list[EvidenceRecord]:
    seen_ev_id: set[str] = set()
    final_records: list[EvidenceRecord] = []

    ranked_per_query = [
        sorted(
            records,
            key=lambda ev: ev.retrieval.channel_scores.get("web_call", 0.0),
            reverse=True
        )
        for records in query_results
    ]

    for record_tuple in zip_longest(*ranked_per_query):
        for one_ev in record_tuple:
            if one_ev is None:
                continue
            ev_id = one_ev.id
            if ev_id in seen_ev_id:
                continue
            seen_ev_id.add(ev_id)
            final_records.append(one_ev)

    return final_records

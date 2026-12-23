from typing import Any, Mapping

from loguru import logger

from engines.common.research_graph_runtime import ResearchNode
from engines.contracts.agent_rules import ROLE_INFOS
from engines.contracts.evidence import EvidenceRecord
from engines.contracts.research_graph_state import SectionState
from engines.contracts.section_definitions import SECTION_DEFINITIONS
from engines.insight_agent.state import InsightState

class SectionPreparationNode(ResearchNode):

    async def __call__(self, state: InsightState) -> dict[str, Any]:
        role = state['role']
        role_info = ROLE_INFOS[role]
        logger.info(f"{role_info.agent_name} 开始初始化固定章节并为各章节选择、排序和截取证据。")

        records_by_id: Mapping[str, EvidenceRecord] = state["records_by_id"]
        section_record_ids: Mapping[str, list[str]] = state["section_record_ids"]
        rerank_scores: Mapping[str, float] = state["rerank_scores"]

        sections: list[SectionState] = []
        section_evidence_records: list[list[EvidenceRecord]] = []

        for definition in SECTION_DEFINITIONS.values():
            sections.append(
                {
                    "section_key": definition.key,
                    "title": definition.title,
                }
            )
            chapter_records = _select_section_records(
                definition.key,
                records_by_id,
                section_record_ids,
                rerank_scores,
            )[:20]
            section_evidence_records.append(chapter_records)

        logger.info(
            f"{role_info.agent_name} 初始化章节完成，总章节数:{len(sections)}，"
            f"各章节证据数量：{[len(x) for x in section_evidence_records]}"
        )

        return {
            "sections": sections,
            "section_evidence_records": section_evidence_records,
        }

def _select_section_records(
    section_key: str,
    records_by_id: Mapping[str, EvidenceRecord],
    section_record_ids: Mapping[str, list[str]],
    rerank_scores: Mapping[str, float],
) -> list[EvidenceRecord]:
    record_id_list = section_record_ids.get(section_key, [])

    matched_records = [
        records_by_id[record_id]
        for record_id in record_id_list
    ]

    return sorted(
        matched_records,
        key=lambda record: rerank_scores.get(record.id, 0.0),
        reverse=True,
    )

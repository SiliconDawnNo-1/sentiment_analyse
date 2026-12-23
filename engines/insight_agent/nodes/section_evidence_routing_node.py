from collections import defaultdict
from functools import lru_cache
from typing import Any, List

import numpy as np
from loguru import logger

from engines.common.research_graph_runtime import ResearchNode
from engines.contracts.agent_rules import ROLE_INFOS
from engines.contracts.evidence import EvidenceRecord
from engines.contracts.section_definitions import get_insight_routing_rules, SECTION_DEFINITIONS
from engines.contracts.settings import get_settings
from engines.insight_agent.state import InsightState
from engines.insight_agent.tools.vector.embedder_small import routing_embedder

class SectionEvidenceRoutingNode(ResearchNode):
    async def __call__(
        self,
        state: InsightState,
    ) -> dict[str, Any]:
        role = state["role"]
        role_info = ROLE_INFOS.get(role)
        logger.info(f"{role_info.agent_name} 开始为章节选择证据")

        evidence_records: List[EvidenceRecord] = list(state["records_by_id"].values())

        if is_semantic_enabled(evidence_records):
            logger.info("开始进行语义匹配证据路由【增强模式】")
            section_record_ids = _route_by_semantics(evidence_records)
        else:
            logger.info("开始进行规则关键词匹配证据路由【兜底降级模式】")
            section_record_ids = _route_by_rules(evidence_records)

        logger.info(f"{role_info.agent_name} 章节候选证据分配完成")
        return {"section_record_ids": section_record_ids}

def is_semantic_enabled(evidence_records: List[EvidenceRecord]) -> bool:
    settings = get_settings()
    if not settings.INSIGHT_SEMANTIC_ROUTING_ENABLED:
        return False
    if not bool(evidence_records):
        return False
    if not settings.INSIGHT_SEMANTIC_ROUTING_MODEL:
        return False
    return True

def _route_by_semantics(evidence_records: List[EvidenceRecord]) -> dict[str, list[str]]:
    contents: List[str] = []
    MAX_SAFE_CHAR = 750
    for record in evidence_records:
        raw_text = (
            f"{' '.join(record.retrieval.matched_queries)} "
            f"{record.document.content}"
        ).strip()
        safe_text = raw_text[:MAX_SAFE_CHAR]
        contents.append(safe_text)

    record_vectors: np.ndarray = routing_embedder.encode(contents)

    section_keys, section_vectors = _get_section_vectors()

    similarities = np.dot(record_vectors, section_vectors.T)

    best_indices: np.ndarray = np.argmax(similarities, axis=1)

    section_record_ids: dict[str, list[str]] = defaultdict(list)

    for record, best_idx in zip(evidence_records, best_indices):
        section_key = section_keys[best_idx]
        section_record_ids[section_key].append(record.id)

    return dict(section_record_ids)

def _route_by_rules(evidence_records: List[EvidenceRecord]) -> dict[str, list[str]]:
    section_record_ids: dict[str, list[str]] = defaultdict(list)

    rules = get_insight_routing_rules()

    for record in evidence_records:
        text = (
            f"{' '.join(record.retrieval.matched_queries)} "
            f"{record.document.content}"
        )

        section_key = next(
            (
                section_key
                for section_key, keywords in rules.items()
                if any(keyword in text for keyword in keywords)
            ),
            None
        )
        if section_key is not None:
            section_record_ids[section_key].append(record.id)

    return dict(section_record_ids)

@lru_cache(maxsize=None)
def _get_section_vectors() -> tuple[list[str], np.ndarray]:
    rules = get_insight_routing_rules()
    section_texts = [
        f"{SECTION_DEFINITIONS[section_key].title}: {' '.join(keywords)}"
        for section_key, keywords in rules.items()
    ]
    section_vectors = routing_embedder.encode(section_texts)
    section_keys = list(rules.keys())
    return section_keys, section_vectors

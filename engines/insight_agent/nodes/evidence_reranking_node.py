from typing import Any, Mapping, List, Dict
from loguru import logger

from engines.common.research_graph_runtime import ResearchNode
from engines.contracts.agent_rules import ROLE_INFOS
from engines.contracts.evidence import EvidenceRecord, RetrievalMeta
from engines.insight_agent.state import InsightState

class EvidenceRerankingNode(ResearchNode):

    async def __call__(self, state: InsightState) -> dict[str, Any]:
        role = state["role"]
        role_info = ROLE_INFOS[role]
        logger.info(f"{role_info.agent_name} 开始执行证据去重合并、重排序")

        retrieved_records:List[EvidenceRecord] = state.get("retrieved_records", [])
        merged_records:List[EvidenceRecord] = _dedupe_and_merge(retrieved_records)
        rerank_scores = _calculate_rerank_scores(merged_records)
        sorted_records = sorted(
            merged_records,
            key=lambda r: rerank_scores.get(r.id, 0.0),
            reverse=True
        )
        records_by_id = {rec.id: rec for rec in sorted_records}

        logger.info(
            f"{role_info.agent_name} 处理完成：原始召回{len(retrieved_records)}条，去重后{len(merged_records)}条"
        )
        return {
            "records_by_id": records_by_id,
            "rerank_scores": rerank_scores
        }

def _dedupe_and_merge(retrieved_records: List[EvidenceRecord]) -> list[EvidenceRecord]:
    id_map: dict[str, EvidenceRecord] = {}
    for record in retrieved_records:
        rid = record.id
        if rid not in id_map:
            id_map[rid] = record
            continue
        exist_record:EvidenceRecord = id_map[rid]
        exist_meta = exist_record.retrieval
        incoming_meta:EvidenceRecord = record.retrieval

        merged_meta: RetrievalMeta = RetrievalMeta(
            matched_queries=list(set(exist_record.retrieval.matched_queries + incoming_meta.matched_queries)),
            channel_scores={
                **exist_record.retrieval.channel_scores, **incoming_meta.retrieval.channel_scores
            }
        )
        new_record = EvidenceRecord(
            document=exist_record.document,
            retrieval=merged_meta
        )
        id_map[rid] = new_record
    return list(id_map.values())

def _calculate_rerank_scores(merged_records: List[EvidenceRecord]) -> dict[str, float]:
    score_map: dict[str, float] = {}
    if not merged_records:
        return score_map

    max_hot = max(r.document.hotness_score for r in merged_records)

    for rec in merged_records:
        recall_score = _calc_recall_channel_score(rec)
        if max_hot > 0:
            norm_hot = rec.document.hotness_score / max_hot
        else:
            norm_hot = 0.0
        final = recall_score * 0.6 + norm_hot * 0.4
        score_map[rec.id] = final
    return score_map

def _calc_recall_channel_score(record: EvidenceRecord) -> float:
    cs = record.retrieval.channel_scores
    db_s = cs.get("db_call", 0.0)
    vec_s = cs.get("semantic_recall", 0.0)
    return db_s * 0.5 + vec_s * 0.5

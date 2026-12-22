import asyncio
from datetime import datetime, timedelta

import jieba.analyse

from engines.contracts.evidence import EvidenceRecord, EvidenceDocument, RetrievalMeta
from engines.contracts.settings import get_settings
from engines.insight_agent.repositories.db_repository import DatabaseSearchRepository
from engines.insight_agent.repositories.vector_repository import VectorSearchRepository
from engines.insight_agent.tools.search_results import SearchResult, SearchHit

class InsightRetrievalService:

    def __init__(self):
        self._db_repository = DatabaseSearchRepository()
        self._vector_repository = (
            VectorSearchRepository() if get_settings().INSIGHT_VECTOR_ENABLED else None
        )

    async def retrieve_evidence(self, query: str) -> list[EvidenceRecord]:
        db_records, vector_records = await asyncio.gather(
            self._retrieve_db_evidence(query),
            self._retrieve_vector_evidence(query)
        )
        return [*db_records, *vector_records]

    async def _retrieve_db_evidence(self, query: str) -> list[EvidenceRecord]:
        search_terms: list[str] = _build_db_search_terms(query)

        db_results: list[SearchResult] = await asyncio.gather(
            *(
                self._db_repository.db_call(search_term, limit=20)
                for search_term in search_terms
            )
        )

        evidence_list: list[EvidenceRecord] = []
        for db_result, search_term in zip(db_results, search_terms):
            for evidence_document in db_result.retrieval_results:
                evidence_list.append(
                    map_document_to_evidence(
                        document=evidence_document,
                        retrieval_channel=db_result.retrieval_channel,
                        matched_query=search_term,
                        channel_score=1.0,
                    )
                )
        return evidence_list

    async def _retrieve_vector_evidence(self, query: str) -> list[EvidenceRecord]:
        vector_repository = self._vector_repository
        if not vector_repository:
            return []

        vector_hits: list[SearchHit] = await asyncio.to_thread(
            vector_repository.vector_call,
            query=query,
            limit=10,
            filter_expression=_build_published_at_filter(),
        )

        max_retrieval_score = max(
            (hit.retrieval_score for hit in vector_hits),
            default=0.0
        )

        evidence_list: list[EvidenceRecord] = []
        for hit in vector_hits:
            if max_retrieval_score > 0:
                normalized_score = hit.retrieval_score / max_retrieval_score
            else:
                normalized_score = 0.0

            evidence_record = map_document_to_evidence(
                document=hit.retrieval_document,
                retrieval_channel=hit.retrieval_channel,
                matched_query=query,
                channel_score=normalized_score,
            )
            evidence_list.append(evidence_record)

        return evidence_list

def _build_db_search_terms(query: str) -> list[str]:
    search_terms = [query]
    for extracted_term in jieba.analyse.extract_tags(query, 2):
        if (
            2 <= len(extracted_term) <= 4
            and extracted_term not in search_terms
        ):
            search_terms.append(extracted_term)
    return search_terms

def _build_published_at_filter() -> str | None:
    filter_days = get_settings().INSIGHT_VECTOR_FILTER_DAYS
    if filter_days <= 0:
        return None
    start_timestamp = int(
        (
            datetime.now()
            - timedelta(days=filter_days)
        ).timestamp()
    )
    return f"published_at >= {start_timestamp}"

def map_document_to_evidence(
    document: EvidenceDocument,
    retrieval_channel: str,
    matched_query: str,
    channel_score: float,
) -> EvidenceRecord:
    return EvidenceRecord(
        document=document,
        retrieval=RetrievalMeta(
            matched_queries=[matched_query],
            channel_scores={
                retrieval_channel: channel_score,
            },
        ),
    )

async def test_real_retrieval_service():
    service = InsightRetrievalService()

    test_query = "校园安全事件"

    print(f"===== 真实检索测试，查询语句：{test_query} =====")
    print(f"向量检索开关：{get_settings().INSIGHT_VECTOR_ENABLED}")

    try:
        all_records = await service.retrieve_evidence(test_query)

        db_recs = [r for r in all_records if "db_call" in r.retrieval.channel_scores]
        vec_recs = [r for r in all_records if "semantic_recall" in r.retrieval.channel_scores]

        print(f"\n总召回记录：{len(all_records)}")
        print(f"DB关键词通道召回：{len(db_recs)} 条")
        print(f"向量语义通道召回：{len(vec_recs)} 条")

        print("\n----- DB通道结果 -----")
        for idx, rec in enumerate(db_recs):
            print(f"\n【DB-{idx+1}】")
            print(f"文档id: {rec.document.doc_id}")
            print(f"命中查询词: {rec.retrieval.matched_queries}")
            print(f"通道得分: {rec.retrieval.channel_scores}")
            print(f"文档片段: {rec.document.content[:100]}...")

        print("\n----- 向量通道结果 -----")
        for idx, rec in enumerate(vec_recs):
            print(f"\n【VEC-{idx+1}】")
            print(f"文档id: {rec.document.doc_id}")
            print(f"命中查询词: {rec.retrieval.matched_queries}")
            print(f"归一化得分: {rec.retrieval.channel_scores}")
            print(f"文档片段: {rec.document.content[:100]}...")

    except Exception as e:
        print(f"\n检索发生异常：{repr(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_real_retrieval_service())

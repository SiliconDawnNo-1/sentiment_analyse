from dataclasses import fields
from datetime import datetime
from typing import Any
from loguru import logger
from pymilvus import AnnSearchRequest, MilvusClient, RRFRanker
from engines.contracts.evidence import Engagement, EvidenceDocument
from engines.contracts.settings import get_settings
from engines.insight_agent.tools.search_results import SearchHit
from engines.insight_agent.tools.vector.embedder import VectorEmbedder
from engines.insight_agent.tools.vector.builder import CollectionSchemaBuilder, MILVUS_OUTPUT_FIELDS

class VectorSearchRepository:
    def __init__(self):
        self._settings = get_settings()
        self.collection_name = self._settings.MILVUS_INSIGHT_COLLECTION
        self._embedder = VectorEmbedder()
        self._milvus_client: MilvusClient | None = None

    @property
    def milvus_client(self) -> MilvusClient:
        if self._milvus_client is None:
            self._milvus_client = MilvusClient(
                uri=self._settings.MILVUS_URI,
                db_name=self._settings.MILVUS_DB_NAME
            )
        return self._milvus_client

    def close(self) -> None:
        if self._milvus_client is not None:
            try:
                self._milvus_client.close()
            finally:
                self._milvus_client = None

    def ensure_collection(self, drop_existing: bool = False) -> None:
        client = self.milvus_client
        if drop_existing and client.has_collection(self.collection_name):
            client.drop_collection(self.collection_name)
        if client.has_collection(self.collection_name):
            return
        builder = CollectionSchemaBuilder(client, self._settings.INSIGHT_DENSE_DIM)
        client.create_collection(
            collection_name=self.collection_name,
            schema=builder.build_collection_schema(),
            index_params=builder.build_index_parameters()
        )
        client.load_collection(self.collection_name)
        logger.info(f"创建Milvus集合 {self.collection_name}")

    def upsert_documents(self, documents: list[EvidenceDocument]) -> int:
        self.ensure_collection()
        embeddings = self._embedder.encode(d.content for d in documents)
        entities = []
        for doc, (dense_vec, sparse_vec) in zip(documents, embeddings):
            if not dense_vec or not sparse_vec:
                continue
            entity = self._to_milvus_entity(doc, dense_vec, sparse_vec)
            entities.append(entity)
        if not entities:
            logger.warning("无有效数据插入Milvus")
            return 0
        self.milvus_client.upsert(collection_name=self.collection_name, data=entities)
        logger.info(f"Milvus成功写入 {len(entities)} 条")
        return len(entities)

    @staticmethod
    def _to_milvus_entity(doc: EvidenceDocument, dense_vector: list[float], sparse_vector: dict[int, float]) -> dict[str, Any]:
        engage_part = {
            f.name: float(doc.engagement.get(f.name, 0.0))
            for f in fields(Engagement)
        }
        return {
            "doc_id": doc.doc_id,
            "platform": doc.platform,
            "source_table": doc.source_table,
            "mysql_primary_key": doc.mysql_primary_key,
            "content": doc.content,
            "published_at": int(doc.published_at.timestamp()),
            **engage_part,
            "hotness_score": doc.hotness_score,
            "dense_vector": dense_vector,
            "sparse_vector": sparse_vector
        }

    def vector_call(self, query: str, limit: int, filter_expression: str | None = None) -> list[SearchHit]:
        if not self.milvus_client.has_collection(self.collection_name):
            logger.warning(f"Milvus集合 {self.collection_name}不存在，跳过检索")
            return []
        embeddings = self._embedder.encode([query])
        if not embeddings:
            return []
        return self._hybrid_search(embeddings[0], limit, filter_expression)

    def _hybrid_search(self, query_emb: tuple[list[float], dict[int, float]], limit: int, filter_expr: str | None) -> list[SearchHit]:
        dense_vec, sparse_vec = query_emb
        filter_arg = {"expr": filter_expr} if filter_expr else {}
        req_dense = AnnSearchRequest(
            data=[dense_vec], anns_field="dense_vector", param={"metric_type": "COSINE"}, limit=limit,** filter_arg
        )
        req_sparse = AnnSearchRequest(
            data=[sparse_vec], anns_field="sparse_vector", param={"metric_type": "IP"}, limit=limit, **filter_arg
        )
        raw = self.milvus_client.hybrid_search(
            collection_name=self.collection_name,
            reqs=[req_dense, req_sparse],
            ranker=RRFRanker(),
            limit=limit,
            output_fields=MILVUS_OUTPUT_FIELDS
        )
        return self._map_hits(raw)

    @staticmethod
    def _map_hits(raw_result: Any) -> list[SearchHit]:
        hits: list[SearchHit] = []
        if not raw_result:
            return hits
        for hit_dict in raw_result[0]:
            entity = hit_dict["entity"]
            engage_dict = {
                f.name: float(entity.get(f.name, 0.0))
                for f in fields(Engagement)
            }
            doc = EvidenceDocument(
                platform=entity["platform"],
                source_table=entity["source_table"],
                mysql_primary_key=entity["mysql_primary_key"],
                content=entity["content"],
                published_at=datetime.fromtimestamp(int(entity["published_at"])),
                engagement=engage_dict,
                hotness_score=float(entity["hotness_score"])
            )
            hit = SearchHit(
                retrieval_score=float(hit_dict["distance"]),
                retrieval_channel="semantic_recall",
                retrieval_document=doc
            )
            hits.append(hit)
        return hits

if __name__ == "__main__":
    repo = VectorSearchRepository()
    try:
        test_query = "高考志愿填报焦虑"
        top_k = 5
        hit_list = repo.vector_call(query=test_query, limit=top_k)
        print(f"\n=====向量检索测试，query:{test_query}，命中{len(hit_list)}条=====\n")
        for idx, hit in enumerate(hit_list, start=1):
            doc = hit.retrieval_document
            print(f"【{idx}】RRF排序得分:{hit.retrieval_score:.4f}")
            print(f"    平台:{doc.platform} | 表:{doc.source_table} | ID:{doc.mysql_primary_key}")
            print(f"    发布时间:{doc.published_at} | 热度:{doc.hotness_score:.1f}")
            print(f"    内容:{doc.content[:80]}...")
            print("-"*80)
    finally:
        repo.close()

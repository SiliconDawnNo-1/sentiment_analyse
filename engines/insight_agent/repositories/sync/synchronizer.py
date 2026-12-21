import asyncio
from loguru import logger
from engines.insight_agent.repositories.vector_repository import VectorSearchRepository
from engines.insight_agent.repositories.sync.reader import DocumentRecordReader
from engines.contracts.evidence import EvidenceDocument

class DocumentRecordSynchronizer:
    def __init__(self):
        self._vector_repo = VectorSearchRepository()
        self._reader = DocumentRecordReader()

    async def full_sync(self, drop_existing: bool = False) -> int:
        logger.info("开始执行全量同步：读取MySQL全部文档...")
        all_docs: list[EvidenceDocument] = await self._reader.read_all_document()
        logger.info(f"读取完成，有效文档数量：{len(all_docs)}")
        await asyncio.to_thread(
            self._vector_repo.ensure_collection,
            drop_existing=drop_existing
        )
        count = await asyncio.to_thread(
            self._vector_repo.upsert_documents,
            all_docs
        )
        logger.success(f"全量同步完成，写入Milvus {count} 条记录")
        return count

async def main():
    sync = DocumentRecordSynchronizer()
    try:
        await sync.full_sync(drop_existing=False)
    finally:
        sync._vector_repo.close()
        from engines.insight_agent.tools.db_connection import connection_manager
        await connection_manager.dispose_engine()

if __name__ == "__main__":
    asyncio.run(main())

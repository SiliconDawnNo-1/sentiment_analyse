import asyncio
from typing import Any

from engines.insight_agent.tools.db_connection import connection_manager
from engines.insight_agent.tools.search_results import SearchResult
from engines.contracts.evidence import EvidenceDocument
from engines.insight_agent.tools.sql import db_sql_statement
from engines.insight_agent.tools.row_mapper import map_db_row_to_evidence_document

class DataBaseSearchRepository:

    def __init__(self):
        self._connect_manager = connection_manager

    async def db_call(self, query: str, limit: int = 100) -> SearchResult:
        session_factory = self._connect_manager.get_async_session_factory()
        async with session_factory() as session:
            rows: list[dict[str, Any]] = await self._fetch_db_rows(session, query, limit)

        records: list[EvidenceDocument] = [map_db_row_to_evidence_document(row) for row in rows]
        return SearchResult(retrieval_channel="db_call", retrieval_results=records)

    async def _fetch_db_rows(self, session, keyword: str, limit: int) -> list[dict[str, Any]]:
        select_sql = db_sql_statement()
        params = {
            "search_term": f"%{keyword}%",
            "limit": limit
        }
        result = await session.execute(select_sql, params)
        return [dict(r) for r in result.mappings().all()]

async def main():
    db_r = DataBaseSearchRepository()
    try:
        result = await db_r.db_call("高考", limit=20)
        print(f"一共获取 {len(result.retrieval_results)} 条记录")
        for item in result.retrieval_results[:3]:
            print(item.platform, item.content[:60])
    finally:
        await connection_manager.dispose_engine()

if __name__ == "__main__":
    asyncio.run(main())

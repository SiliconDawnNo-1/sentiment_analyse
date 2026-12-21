import asyncio
from typing import Any

from engines.insight_agent.tools.db_connection import connection_manager
from engines.contracts.evidence import EvidenceDocument
from engines.insight_agent.tools.sql import vector_sql_statement
from engines.insight_agent.tools.row_mapper import map_db_row_to_evidence_document

class DocumentRecordReader:
    def __init__(self):
        self._connection_manager = connection_manager

    async def read_all_document(self) -> list[EvidenceDocument]:
        session_factory = self._connection_manager.get_async_session_factory()
        async with session_factory() as session:
            stem = vector_sql_statement()
            res = await session.execute(stem)
            rows: list[dict[str, Any]] = [dict(r) for r in res.mappings().all()]

        result_list: list[EvidenceDocument] = [map_db_row_to_evidence_document(row) for row in rows]
        return result_list

async def main():
    db_r = DocumentRecordReader()
    try:
        result = await db_r.read_all_document()
        print(f"一共获取 {len(result)} 条记录")
    finally:
        await connection_manager.dispose_engine()

if __name__ == "__main__":
    asyncio.run(main())

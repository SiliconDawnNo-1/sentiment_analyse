import hashlib
from urllib.parse import urlparse
from typing import List

from engines.contracts.evidence import EvidenceDocument, EvidenceRecord, RetrievalMeta
from engines.media_agent.web_search.factory import WebSearchClient
from engines.media_agent.web_search.search_results import (
    SearchProviderResponse,
    SearchTool,
    WebpageResult,
)

class MediaRetrievalService:

    def __init__(self) -> None:
        self._web_search_client = WebSearchClient()

    async def retrieve_evidence(
        self,
        tool_name: SearchTool,
        query: str,
    ) -> list[EvidenceRecord]:
        provider_resp = await self._dispatch_search(tool_name, query)
        evidence_records = _map_to_evidence_records(provider_resp, matched_query=query)
        return evidence_records

    async def _dispatch_search(
        self,
        tool_name: SearchTool,
        query: str,
    ) -> SearchProviderResponse:
        match tool_name:
            case "source_search":
                return await self._web_search_client.source_search(query)
            case "realtime_search":
                return await self._web_search_client.realtime_search(query)
            case _:
                return await self._web_search_client.comprehensive_search(query)

def _map_to_evidence_records(
    response: SearchProviderResponse,
    matched_query: str,
) -> list[EvidenceRecord]:
    records: list[EvidenceRecord] = []
    for page in response.webpages:
        source_name = _extract_source_name(page.url)
        content = page.content
        records.append(
            EvidenceRecord(
                document=EvidenceDocument(
                    platform=source_name,
                    source_table="webpage",
                    mysql_primary_key=_generate_content_hash_id(content),
                    content=content,
                    published_at=page.date,
                    url=page.url,
                    title=page.title,
                    source_name=source_name,
                ),
                retrieval=RetrievalMeta(
                    matched_queries=[matched_query],
                    channel_scores={"web_call": page.score},
                ),
            )
        )
    return records

def _extract_source_name(url: str) -> str:
    hostname = urlparse(url).hostname
    if not hostname:
        return "unknown_web"
    hostname = hostname.lower()
    return hostname.removeprefix("www.")

def _generate_content_hash_id(content: str) -> str:
    normalized_content = " ".join(content.split()).strip()
    raw_key = normalized_content
    return hashlib.md5(raw_key.encode("utf-8")).hexdigest()

if __name__ == "__main__":
    import asyncio

    async def demo() -> None:
        service = MediaRetrievalService()
        query = "高考舆情"
        tools: list[SearchTool] = ["comprehensive_search", "source_search", "realtime_search"]
        for tool in tools:
            print(f"\n=====测试工具 {tool} =====")
            records = await service.retrieve_evidence(tool_name=tool, query=query)
            print(f"获取证据条数={len(records)}")
            for idx, rec in enumerate(records[:2], start=1):
                doc = rec.document
                score = rec.retrieval.channel_scores.get("web_call", 0.0)
                print(f"[{idx}] domain={doc.platform}, mysql_primary_key={doc.mysql_primary_key}, score={score:.2f}, title={doc.title[:60]}")

    asyncio.run(demo())

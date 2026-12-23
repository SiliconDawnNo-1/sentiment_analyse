import datetime
from typing import Any

from engines.common.retries import with_retry
from engines.contracts.settings import get_settings
from engines.media_agent.web_search.base import BaseSearchClient
from engines.media_agent.web_search.search_results import (
    SearchProviderResponse,
    WebpageResult,
)

AUTHORITATIVE_SOURCES = (
    "www.gov.cn,news.cn,xinhuanet.com,people.com.cn,"
    "news.cctv.com,chinanews.com.cn"
)

SOCIAL_SOURCES = "weibo.com,zhihu.com,toutiao.com"

REALTIME_WEEKS = 1

TOP_K_COMPREHENSIVE = 15
TOP_K_SOURCE = 10
TOP_K_REALTIME = 5

class AnspireSearchClient(BaseSearchClient):

    def __init__(self) -> None:
        super().__init__()
        settings = get_settings()
        self.api_key = settings.ANSPIRE_API_KEY
        self.base_url = settings.ANSPIRE_BASE_URL
        self.headers = self.build_request_headers(self.api_key)

    async def comprehensive_search(self, query: str) -> SearchProviderResponse:
        return await self._execute_search(query=query, top_k=TOP_K_COMPREHENSIVE)

    async def source_search(self, query: str) -> SearchProviderResponse:
        return await self._execute_search(
            query=query,
            top_k=TOP_K_SOURCE,
            insite=AUTHORITATIVE_SOURCES
        )

    async def realtime_search(self, query: str) -> SearchProviderResponse:
        to_time = datetime.datetime.now()
        from_time = to_time - datetime.timedelta(weeks=REALTIME_WEEKS)
        return await self._execute_search(
            query=query,
            top_k=TOP_K_REALTIME,
            insite=SOCIAL_SOURCES,
            from_time=from_time.strftime("%Y-%m-%d %H:%M:%S"),
            to_time=to_time.strftime("%Y-%m-%d %H:%M:%S"),
        )

    @with_retry
    async def _execute_search(
            self,
            query: str,
            top_k: int,
            insite: str = "",
            from_time: str = "",
            to_time: str = "",
    ) -> SearchProviderResponse:
        params = {
            "query": query,
            "top_k": top_k,
            "Insite": insite,
            "FromTime": from_time,
            "ToTime": to_time,
        }
        resp_dict = await self.send_request(
            method="GET",
            url=self.base_url,
            kwargs={
                "headers": self.headers,
                "params": params
            }
        )
        return self._process_response(resp_dict, query)

    @staticmethod
    def _process_response(response_dict: dict[str, Any], query: str) -> SearchProviderResponse:
        raw_results = response_dict.get("results", [])
        webpage_list: list[WebpageResult] = []
        for item in raw_results:
            webpage_list.append(
                WebpageResult(
                    title=item.get("title", ""),
                    url=item.get("url", ""),
                    content=item.get("content", ""),
                    date=item.get("date", ""),
                    score=float(item.get("score", 0.0)),
                )
            )
        return SearchProviderResponse(query=query, webpages=webpage_list)

if __name__ == "__main__":
    import asyncio

    async def demo() -> None:
        client = AnspireSearchClient()
        q = "高考舆情"
        res_comprehensive = await client.comprehensive_search(q)
        print(f"综合搜索返回条数:{len(res_comprehensive.webpages)}")

        res_source = await client.source_search(q)
        print(f"溯源搜索返回条数:{len(res_source.webpages)}")

        res_realtime = await client.realtime_search(q)
        print(f"实时搜索返回条数:{len(res_realtime.webpages)}")

    asyncio.run(demo())

from abc import ABC, abstractmethod
from typing import Any, TypedDict
import httpx

from engines.media_agent.web_search.search_results import SearchProviderResponse

class HttpRequestOptions(TypedDict, total=False):
    headers: dict[str, str]
    params: dict[str, Any]
    json: dict[str, Any]

class BaseSearchClient(ABC):

    def __init__(self) -> None:
        pass

    @staticmethod
    def build_request_headers(api_key: str, *, accept: str = "application/json") -> dict[str, str]:
        return {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": accept,
        }

    async def send_request(
        self,
        method: str,
        url: str,
        kwargs: HttpRequestOptions,
    ) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.request(
                method=method,
                url=url,
                headers=kwargs.get("headers"),
                params=kwargs.get("params"),
                json=kwargs.get("json"),
            )
            resp.raise_for_status()
            return resp.json()

    @abstractmethod
    async def comprehensive_search(self, query: str) -> SearchProviderResponse:
        ...

    @abstractmethod
    async def source_search(self, query: str) -> SearchProviderResponse:
        ...

    @abstractmethod
    async def realtime_search(self, query: str) -> SearchProviderResponse:
        ...

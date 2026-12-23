from engines.media_agent.web_search.base import BaseSearchClient
from engines.media_agent.web_search.providers.anspire_client import AnspireSearchClient
from engines.media_agent.web_search.search_results import SearchProviderResponse

class WebSearchClient:

    def __init__(self) -> None:
        self._client: BaseSearchClient = AnspireSearchClient()

    async def comprehensive_search(self, query: str) -> SearchProviderResponse:
        return await self._client.comprehensive_search(query)

    async def source_search(self, query: str) -> SearchProviderResponse:
        return await self._client.source_search(query)

    async def realtime_search(self, query: str) -> SearchProviderResponse:
        return await self._client.realtime_search(query)

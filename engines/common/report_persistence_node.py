from typing import Any, Dict

from engines.common.research_graph_runtime import ResearchNode
from engines.contracts.research_graph_state import ResearchGraphState

class ReportPersistenceNode(ResearchNode):

    async def __call__(
        self,
        state: ResearchGraphState[Any],
    ) -> Dict[str, Any]:
        return {}

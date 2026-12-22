from typing import Any, Dict

from engines.common.research_graph_runtime import ResearchNode
from engines.insight_agent.state import InsightState

class SectionEvidenceRoutingNode(ResearchNode):

    async def __call__(
        self,
        state: InsightState,
    ) -> Dict[str, Any]:
        pass

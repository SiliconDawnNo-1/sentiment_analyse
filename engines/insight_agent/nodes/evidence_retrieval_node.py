import dataclasses
from typing import Any
from loguru import logger
from engines.common.research_graph_runtime import ResearchNode
from engines.contracts.agent_rules import ROLE_INFOS

from engines.contracts.evidence import EvidenceRecord
from engines.insight_agent.state import InsightState
from engines.insight_agent.tools.retrieval_service import InsightRetrievalService

class EvidenceRetrievalNode(ResearchNode):
    async def __call__(self, state: InsightState) -> dict[str, Any]:
        role = state['role']
        role_info = ROLE_INFOS[role]
        logger.info(f"{role_info.agent_name} 开始执行私域信息检索")
        evidence_records = await InsightRetrievalService().retrieve_evidence(state["query"])
        logger.info(f"{role_info.agent_name} 私域信息检索完成，原始召回数量:{len(evidence_records)}")
        return {"retrieved_records": evidence_records}

import asyncio
from pathlib import Path
from typing import Callable, Awaitable

from engines.common.llm import LLMClient
from engines.common.research_tasks import research_task_manager
from engines.common.reports import get_output_dir
from engines.contracts.agent_rules import ROLE_KEY
from engines.insight_agent.agent import insight_agent_handler
from engines.media_agent.agent import media_agent_handler
from engines.common.logger import route_logs_by_role
from loguru import logger

AgentHandler = Callable[
    [
        str,
        str,
        str,
        LLMClient,
        str,
        Awaitable | None
    ] ,
    Awaitable[None]
]

class ResearchAgentOrchestrator:

    def __init__(self):
        self._agent_handlers : dict[ROLE_KEY,AgentHandler] = {
            "insight" : insight_agent_handler,
            "media"  : media_agent_handler
        }

    def dispatch_tasks(self, task_id: str, query: str) -> None:
        for role , agent_handler in  self._agent_handlers.items():
            research_task_manager.submit_task(
                self._execute_research_task(task_id,role,query))

    async def _execute_research_task(self, task_id: str, role: ROLE_KEY, query: str) -> None:
        with route_logs_by_role(role=role):
            try:
                llm_client = LLMClient.from_role(role)
                output_dir = get_output_dir(task_id=task_id, role=role)
                logger.info(f"模拟{role}被启动, 参数为: {task_id},{query},{role},{llm_client},{output_dir}")
                await self._agent_handlers[role](task_id,query,role,llm_client,output_dir,None)
            except Exception as e:
                logger.exception(f"{role}执行报错,错误信息:{e}")

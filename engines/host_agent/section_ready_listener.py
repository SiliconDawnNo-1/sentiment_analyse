import asyncio
from typing import Any

from loguru import logger

from engines.common.events import (
    EventType,
    publish_host_discussion_message,
    subscribe,
    unsubscribe
)
from engines.common.research_tasks import research_task_manager
from engines.contracts.agent_rules import role_display_name
from engines.host_agent.graph import build_graph
from engines.host_agent.section_judge import HostSectionJudge
from engines.host_agent.section_pair_store import SectionPairStore
from engines.host_agent.state import HostState

class SectionReadyListener:

    def __init__(self) -> None:
        self._graph = build_graph(HostSectionJudge())
        self._host_states: dict[str, HostState] = {}
        self._event_queue: asyncio.Queue[dict[str, Any]]

    def start(self) -> None:
        self._event_queue = asyncio.Queue()
        subscribe(EventType.SECTION_READY, self._enqueue_event)
        research_task_manager.submit_task(self._process_events())
        logger.info("SectionReadyListener: 已启动 Host 章节研判")

    def stop(self) -> None:
        unsubscribe(self._enqueue_event)
        self._host_states.clear()
        logger.info("SectionReadyListener: 已停止")

    def _enqueue_event(
            self,
            _event_type: EventType,
            event_payload: dict[str, Any],
    ) -> None:
        self._event_queue.put_nowait(event_payload)

    async def _process_events(self) -> None:
        while True:
            event_payload = await self._event_queue.get()
            task_id = event_payload["task_id"]

            host_state = self._host_states.get(task_id)
            if host_state is None:
                host_state = {
                    "task_id": task_id,
                    "section_pair_store": SectionPairStore(),
                    "judgements": []
                }

            invocation_state: HostState = {
                **host_state,
                "event_payload": event_payload
            }

            updated_state: HostState = await self._graph.ainvoke(invocation_state)

            discussion_events = updated_state["discussion_events"]

            self._host_states[task_id] = {
                "task_id": task_id,
                "section_pair_store": updated_state["section_pair_store"],
                "judgements": updated_state["judgements"]
            }

            for discussion_event in discussion_events:
                logger.info(
                    f"【{role_display_name('host')}】发送讨论事件 "
                    f"来源={role_display_name(discussion_event.source):<12} "
                    f"章节={discussion_event.section_key:<10} "
                    f"内容={discussion_event.content[:20]}..."
                )
                publish_host_discussion_message(discussion_event)

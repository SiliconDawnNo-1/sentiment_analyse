import asyncio
import uuid
from dataclasses import dataclass
from typing import Coroutine

@dataclass(slots=True)
class ResearchTask:
    query: str
    task_id: str

class ResearchTaskManager:

    def __init__(self):
        self.research_tasks: dict[str, ResearchTask] = {}
        self.async_tasks: set[asyncio.Task] = set()

    def create_research_task(self, query: str) -> ResearchTask:
        research_task = ResearchTask(query=query, task_id=str(uuid.uuid4().hex))
        self.research_tasks[research_task.task_id] = research_task
        return research_task

    def get_research_task(self, task_id: str) -> ResearchTask:
        return self.research_tasks[task_id]

    def submit_task(self, coroutine: Coroutine) -> asyncio.Task:
        task = asyncio.create_task(coroutine)
        self.async_tasks.add(task)
        task.add_done_callback(self.async_tasks.discard)
        return task

    async def cancel_all_tasks(self):
        tasks = tuple(task for task in self.async_tasks if not task.done())
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

research_task_manager = ResearchTaskManager()

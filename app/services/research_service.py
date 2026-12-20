from engines.common.reports import get_output_dir
from engines.orchestration.agent_orchestrator import ResearchAgentOrchestrator
from engines.common.research_tasks import research_task_manager
from pathlib import Path

class ResearchService:

    def __init__(self):
        self._orchestrator = ResearchAgentOrchestrator()

    def research(self ,query:str) -> str:
        task = research_task_manager.create_research_task(query)
        self._orchestrator.dispatch_tasks(task_id = task.task_id , query =query )
        return task.task_id

    def get_research_results(self,task_id:str) -> tuple[str,dict[str,str]]:
        results : dict[str,str] = {}

        roles : list[str] = ["media","insight"]

        for role in roles:
            role_md : Path = Path(get_output_dir(task_id=task_id,role=role))/ "report.md"
            if role_md.is_file():
                content =  role_md.read_text(encoding="utf-8")
                results[role] = content

        if not results:
            raise ValueError(f"{task_id}公域和私域没有任何报告生成!!")

        return task_id,results

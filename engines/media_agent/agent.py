from typing import Optional
from engines.common.llm import LLMClient
from engines.common.reports import get_output_dir, save_report
from loguru import logger
from engines.common.logger import route_logs_by_role

async def invoke_media_agent(
        task_id: str,
        query: str,
        role: str,
        llm_client: LLMClient,
        output_dir: str,
        progress_callback: Optional = None
) -> None:

    logger.info(f"模拟media_agent 开始工作了!")

    save_report(output_dir=output_dir,
                filename="report.md",
                content="## xxxx "
                )

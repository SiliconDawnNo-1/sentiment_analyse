from fastapi import APIRouter, Query

from app.dependencies import HostServiceDep
from app.schemas.host_schema import HostDiscussionRecordsResponse

router = APIRouter(prefix="/api/host", tags=["主持人 Agent"])

@router.get(
    "/discussion",
    response_model=HostDiscussionRecordsResponse,
    description=" 获取讨论区里收集到的发言记录；数据来自内存buffer，进程重启丢失"
)
def get_host_discussion_records_endpoint(
        service: HostServiceDep,
        task_id: str = Query(..., description="任务唯一task_id")
):
    discussion_records = service.get_discussion_records(task_id)
    return HostDiscussionRecordsResponse(**discussion_records)

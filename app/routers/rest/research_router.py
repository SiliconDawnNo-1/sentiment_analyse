from fastapi import APIRouter

from app.schemas.research_schema import QuerySearchRequest, QuerySearchResponse, QueryResultsResponse
from app.dependencies import ResearchServiceDep

research_router = APIRouter(prefix="/api/research",tags=['关键字检索管理接口'])

@research_router.post(path="",summary="关键字检索接口")
async def query_search(request: QuerySearchRequest, research_service: ResearchServiceDep):

    task_id = research_service.research(request.query)
    return QuerySearchResponse(task_id=task_id)

@research_router.get(path="",summary="检索结果接口")
def query_results(task_id:str, research_service: ResearchServiceDep):

    task_id, results = research_service.get_research_results(task_id)
    return QueryResultsResponse(task_id=task_id, results=results)

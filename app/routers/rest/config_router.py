from fastapi import APIRouter

from app.schemas.config_schema import QueryConfigResponse, UpdateConfigResponse, UpdateConfigRequest
from app.dependencies import ConfigServiceDep

config_router = APIRouter(prefix="/api/config",tags=['配置管理接口'])

@config_router.get(path="" , response_model= QueryConfigResponse,  summary="查询所有配置参数的接口")
def query_config_info(config_service:ConfigServiceDep):

    config = config_service.get_config_info()
    query_config_response = QueryConfigResponse(config=config)
    return query_config_response

@config_router.post(path="" , response_model=UpdateConfigResponse, summary="更新指定配置的接口")
def update_config_info(update_info:UpdateConfigRequest , config_service:ConfigServiceDep):
    config = update_info.root
    config_service.update_config_info(config_info=config)
    update_config_response = UpdateConfigResponse(status="ok")
    return update_config_response

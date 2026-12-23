from typing import Annotated

from fastapi.params import Depends

from app.services.config_service import ConfigService
from app.services.lifecycle.lifecycle_service import AppLifecycleManager
from app.services.research_service import ResearchService
from engines.host_agent.host_service import HostService

_config_service = ConfigService()

def _get_config_service():
    return _config_service

ConfigServiceDep = Annotated[ConfigService, Depends(_get_config_service)]

_research_service = ResearchService()

def _get_research_service():
    return _research_service

ResearchServiceDep = Annotated[ResearchService, Depends(_get_research_service)]

_host_service: HostService = HostService()

def get_host_service() -> HostService:
    return _host_service

HostServiceDep = Annotated[HostService, Depends(get_host_service)]

_lifecycle_manager = AppLifecycleManager(_host_service)

def get_lifecycle_manager() -> AppLifecycleManager:
    return _lifecycle_manager

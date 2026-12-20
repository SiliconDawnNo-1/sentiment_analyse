from typing import Annotated
from fastapi.params import Depends
from requests import Request

from app.services.config_service import  ConfigService
from app.services.research_service import ResearchService

_config_service = ConfigService()

def _get_config_service():
    return _config_service

ConfigServiceDep =Annotated[ConfigService,Depends(_get_config_service)]

_research_service = ResearchService()

def _get_research_service():
    return _research_service

ResearchServiceDep = Annotated[ResearchService, Depends(_get_research_service)]

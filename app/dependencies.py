from typing import Annotated
from fastapi.params import Depends
from requests import Request

from app.services.config_service import  ConfigService

_config_service = ConfigService()

def _get_config_service():
    return _config_service

ConfigServiceDep =Annotated[ConfigService,Depends(_get_config_service)]

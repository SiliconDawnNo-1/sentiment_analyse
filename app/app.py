from fastapi import FastAPI
from app.exceptions.exception_handlers import register_exception_handlers
from app.routers.rest.config_router import config_router
from app.routers.rest.research_router import research_router

app = FastAPI(
    title="超级舆情分析系统",
    description="双路检索,主持研判,最终报告,舆情分析!",
    version = "1.0"
)

register_exception_handlers(app=app)

app.include_router(router=config_router)
app.include_router(router=research_router)

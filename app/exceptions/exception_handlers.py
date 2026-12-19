from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from loguru import logger

def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(LookupError)
    async def handle_missing_resource(_request: Request, exc: LookupError) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)}
        )

    @app.exception_handler(ValueError)
    async def handle_invalid_input(_request: Request, exc: ValueError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)}
        )

    @app.exception_handler(RuntimeError)
    async def handle_state_conflict(_request: Request, exc: RuntimeError) -> JSONResponse:
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)}
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception(f"服务端未捕获异常: {exc}")
        return JSONResponse(
            status_code=500,
            content={"detail": f"服务内部异常：{str(exc)}"}
        )

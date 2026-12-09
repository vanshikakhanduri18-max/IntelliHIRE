from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exception.api_exception import ApiException


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(ApiException, handle_api_exception)


async def handle_api_exception(_: Request, exception: ApiException) -> JSONResponse:
    return JSONResponse(
        status_code=exception.error_code.http_status,
        content={"code": exception.error_code.name, "detail": exception.message},
    )

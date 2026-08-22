from fastapi import Request, status
from fastapi.responses import JSONResponse

from app.exceptions.base import AppError


async def main_exception_handler(
    request: Request, exc: AppError | Exception
) -> JSONResponse:
    if isinstance(exc, AppError):
        return JSONResponse(
            status_code=exc.status,
            content={"detail": exc.message},
        )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Unexpected server error"},
    )

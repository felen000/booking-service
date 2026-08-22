import logging
import sys

from fastapi import FastAPI

from app.exceptions.base import AppError
from app.exceptions.handlers import main_exception_handler
from app.routers import main_router

app = FastAPI(title="Booking Service")

app.include_router(main_router)
stream_handler = logging.StreamHandler(sys.stdout)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s",
    handlers=[stream_handler],
)

app.add_exception_handler(AppError, main_exception_handler)

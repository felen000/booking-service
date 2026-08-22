from fastapi import APIRouter

from app.routers.auth import router as auth_router
from app.routers.booking import router as booking_router
from app.routers.rooms import router as room_router

main_router = APIRouter(prefix="/api")

main_router.include_router(auth_router)
main_router.include_router(room_router)
main_router.include_router(booking_router)

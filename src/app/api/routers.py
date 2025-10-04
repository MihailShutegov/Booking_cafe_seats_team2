from fastapi import APIRouter

from app.api.endpoints import booking_router, user_router
from app.core.constants import Constants

main_router = APIRouter()

main_router.include_router(user_router)
main_router.include_router(
    booking_router,
    prefix=Constants.BOOKING_PREFIX,
    tags=Constants.BOOKING_TAGS,
)

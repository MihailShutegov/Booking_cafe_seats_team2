from fastapi import APIRouter

from app.api.endpoints import (
    actions_router,
    booking_router,
    cafes_router,
    dish_router,
    media_router,
    table_router,
    timeslot_router,
    user_router,
)
from app.core.constants import Constants

main_router = APIRouter()

main_router.include_router(user_router)
main_router.include_router(
    media_router,
    prefix=Constants.MEDIA_PREFIX,
    tags=Constants.MEDIA_TAGS,
)
main_router.include_router(
    actions_router,
    prefix=Constants.ACTIONS_PREFIX,
    tags=Constants.ACTIONS_TAGS,
)
main_router.include_router(
    dish_router,
    prefix=Constants.DISHES_PREFIX,
    tags=Constants.DISHES_TAGS,
)
main_router.include_router(
    booking_router,
    prefix=Constants.BOOKING_PREFIX,
    tags=Constants.BOOKING_TAGS,
)
main_router.include_router(
    cafes_router,
    prefix=Constants.CAFES_PREFIX,
    tags=Constants.CAFES_TAGS,
)

main_router.include_router(
    table_router,
    prefix=Constants.TABLES_PREFIX,
    tags=Constants.TABLES_TAGS,
)
main_router.include_router(
    timeslot_router,
    prefix=Constants.TIMESLOT_PREFIX,
    tags=Constants.TIMESLOT_TAGS,
)

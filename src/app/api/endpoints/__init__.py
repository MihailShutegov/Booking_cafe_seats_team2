from app.api.endpoints.user import router as user_router  # noqa
from app.api.endpoints.media import router as media_router
from app.api.endpoints.actions import router as actions_router
from app.api.endpoints.booking import router as booking_router
from app.api.endpoints.media import router as media_router
from app.api.endpoints.timeslot import router as timeslot_router
from app.api.endpoints.user import router as user_router

__all__ = [
    'actions_router',
    'media_router',
    'timeslot_router',
    'user_router', 'booking_router'
]

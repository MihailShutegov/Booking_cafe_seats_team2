from app.api.endpoints.booking import router as booking_router  # noqa
from app.api.endpoints.user import router as user_router  # noqa
from app.api.endpoints.media import router as media_router
from app.api.endpoints.actions import router as actions_router
from app.api.endpoints.dish import router as dish_router

__all__ = ['user_router', 'media_router', 'actions_router', 'booking_router', 'dish_router']
from app.api.endpoints.cafes import router as cafes_router
from app.api.endpoints.table import router as table_router
from app.api.endpoints.timeslot import router as timeslot_router

__all__ = [
    'user_router',
    'media_router',
    'actions_router',
    'booking_router',
    'cafes_router',
    'table_router',
    'timeslot_router'
]

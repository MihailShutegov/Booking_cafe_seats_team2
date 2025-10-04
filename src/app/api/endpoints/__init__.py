from app.api.endpoints.booking import router as booking_router # noqa
from app.api.endpoints.user import router as user_router # noqa

__all__ = ['booking_router', 'user_router']

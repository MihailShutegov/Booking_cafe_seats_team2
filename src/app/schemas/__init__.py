from app.schemas.action import (
    ActionBase,
    ActionCreate,
    ActionRead,
    ActionUpdate,
)
from app.schemas.base import BaseEntity
from app.schemas.booking import BookingCreate, BookingInfo, BookingUpdate
from app.schemas.cafe import CafeCreate, CafeInfo, CafeShortInfo, CafeUpdate
from app.schemas.dish import DishCreate, DishInfo, DishUpdate
from app.schemas.error import CustomError
from app.schemas.media import MediaBase, MediaCreate, MediaRead, MediaResponse
from app.schemas.table import (
    TableBase,
    TableCreate,
    TableInfo,
    TableShortInfo,
    TableUpdate,
)
from app.schemas.timeslot import (
    TimeSlotCreate,
    TimeSlotInfo,
    TimeSlotShortInfo,
    TimeSlotUpdate,
)
from app.schemas.user import (
    UserBase,
    UserCreate,
    UserCreateByAdmin,
    UserRead,
    UserShortInfo,
    UserUpdate,
    UserUpdateRole,
)

# Rebuild models after all imports to resolve forward references
DishInfo.model_rebuild()
CafeInfo.model_rebuild()
BookingInfo.model_rebuild()

__all__ = [
    'ActionBase',
    'ActionCreate',
    'ActionRead',
    'ActionUpdate',
    'BaseEntity',
    'BookingCreate',
    'BookingInfo',
    'BookingUpdate',
    'CafeCreate',
    'CafeInfo',
    'CafeShortInfo',
    'CafeUpdate',
    'CustomError',
    'DishCreate',
    'DishInfo',
    'DishUpdate',
    'MediaBase',
    'MediaCreate',
    'MediaRead',
    'MediaResponse',
    'TableBase',
    'TableCreate',
    'TableInfo',
    'TableShortInfo',
    'TableUpdate',
    'TimeSlotCreate',
    'TimeSlotInfo',
    'TimeSlotShortInfo',
    'TimeSlotUpdate',
    'UserBase',
    'UserCreate',
    'UserCreateByAdmin',
    'UserRead',
    'UserShortInfo',
    'UserUpdate',
    'UserUpdateRole',
]

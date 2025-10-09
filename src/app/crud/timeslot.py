

from app.crud.base import CRUDBase
from app.models import TimeSlot


class CRUDTimeslot(CRUDBase):
    """CRUD класс для работы с объектами модели TimeSlot."""


timeslot_crud = CRUDTimeslot(TimeSlot)

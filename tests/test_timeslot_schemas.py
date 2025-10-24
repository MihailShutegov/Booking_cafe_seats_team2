"""Тесты для Pydantic схем для ременных слотов."""

from datetime import time

import pytest
from pydantic import ValidationError

from app.schemas.timeslot import TimeSlotCreate, TimeSlotUpdate


class TestTimeSlotSchemas:
    """Тесты для Pydantic схем для ременных слотов."""

    def test_valid_timeslot_create(self) -> None:
        """Тест корректных данных для создания слота."""
        data = {
            'start_time': '13:00:00',
            'end_time': '14:00:00',
            'description': 'Описание слота',
            'cafe_id': 1,
        }
        timeslot = TimeSlotCreate(**data)
        assert timeslot.description == data['description']
        assert timeslot.cafe_id == data['cafe_id']
        assert timeslot.start_time == time(13, 0, 0)
        assert timeslot.end_time == time(14, 0, 0)

    @pytest.mark.parametrize('missing_field', [
        'start_time', 'end_time', 'description', 'cafe_id',
    ])
    def test_timeslot_create_with_missing_field(
        self,
        missing_field: str,
    ) -> None:
        """Тест отсутствия обязательных полей при создании слота."""
        valid_data = {
            'start_time': '13:00:00',
            'end_time': '14:00:00',
            'description': 'Описание слота',
            'cafe_id': 1,
        }
        invalid_data = valid_data.copy()
        del invalid_data[missing_field]
        with pytest.raises(ValidationError):
            TimeSlotCreate(**invalid_data)

    @pytest.mark.parametrize('field', [
        {'description': 'Новое писание слота'},
        {'cafe_id': 2},
    ])
    def test_timeslot_update_partial(self, field: dict) -> None:
        """Тест частичного обновления слота времени."""
        data = field
        timeslot = TimeSlotUpdate(**data)
        assert dict(timeslot)[list(field.keys())[0]] == list(field.values())[0]

    @pytest.mark.parametrize('invalid_field', [
        ('start_time', '16:00:00'),
        ('cafe_id', -4),
    ])
    def test_invalid_time_data(self, invalid_field: tuple) -> None:
        """Тест не корректных данных."""
        valid_data = {
            'start_time': '14:00:00',
            'end_time': '15:00:00',
            'description': 'Описание слота',
            'cafe_id': 1,
        }
        invalid_data = valid_data.copy()
        invalid_data[invalid_field[0]] = invalid_field[1]
        with pytest.raises(ValidationError):
            TimeSlotCreate(**invalid_data)

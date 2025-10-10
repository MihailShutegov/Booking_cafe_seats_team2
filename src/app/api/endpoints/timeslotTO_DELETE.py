from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

router = APIRouter()

@router.get("/cafes/{cafe_id}/time-slots", response_model=list[TimeSlotResponse])
async def get_time_slots_by_cafe(
    cafe_id: int,
    is_admin: bool = Depends(get_current_user_is_admin),
    db: Session = Depends(get_db)  # Зависимость для получения сессии БД
):
    # Базовый запрос
    query = select(TimeSlot).where(TimeSlot.cafe_id == cafe_id)
    
    # Если не администратор - только активные слоты
    if not is_admin:
        query = query.where(TimeSlot.is_active == True)
    
    # Выполняем запрос
    time_slots = db.scalars(query).all()
    
    return time_slots


### Версия с обработкой ошибок
@router.get("/cafes/{cafe_id}/time-slots", response_model=list[TimeSlotResponse])
async def get_time_slots_by_cafe(
    cafe_id: int,
    is_admin: bool = Depends(get_current_user_is_admin),
    db: Session = Depends(get_db)
):
    try:
        query = select(TimeSlot).where(TimeSlot.cafe_id == cafe_id)
        
        if not is_admin:
            query = query.where(TimeSlot.is_active == True)
        
        time_slots = db.scalars(query).all()
        
        return time_slots
        
    except Exception as e:
        # Логирование ошибки
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
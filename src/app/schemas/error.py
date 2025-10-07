from pydantic import BaseModel


class CustomError(BaseModel):
    """Схема отображения ошибок."""

    code: int
    message: str

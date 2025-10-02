from contextlib import asynccontextmanager

from fastapi import FastAPI

from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routers import main_router
from app.core.config import settings
from app.core.init_db import create_first_superuser
from app.logging import app_logger_instance as logger
from app.logging.middleware import LoggingMiddleware
from app.logging.error_handler import error_handler


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Менеджер жизненного цикла приложения."""
    logger.info('Запуск приложения')
    await create_first_superuser()
    logger.info('Приложение успешно запущено')
    yield
    logger.info('Завершение работы приложения')


app = FastAPI(
    title=settings.app_title,
    lifespan=lifespan,
)

app.add_middleware(LoggingMiddleware)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Обработчик HTTP исключений."""
    return await error_handler.handle_http_exception(request, exc)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    """Обработчик ошибок валидации."""
    logger.error(
        f'Ошибка валидации: {exc.errors()} - Путь: {request.url.path}'
    )
    return JSONResponse(
        status_code=422,
        content={'detail': exc.errors(), 'status_code': 422}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Обработчик общих исключений."""
    return await error_handler.handle_general_exception(request, exc)

app.include_router(main_router)

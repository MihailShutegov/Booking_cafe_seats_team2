import io
import os
import uuid
from pathlib import Path

import aiofiles
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Constants, Descriptions, Messages
from app.core.db import get_async_session
from app.core.image_processor import ImageProcessor
from app.core.user import admin_or_manager
from app.crud.media import media_crud
from app.logging.logger import get_logger
from app.models.user import User
from app.schemas.media import MediaCreate, MediaResponse

router = APIRouter()
logger = get_logger(__name__)

MEDIA_DIR = Path(Constants.MEDIA_DIR) / 'images'
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

# Антивирусная проверка (опционально)
try:
    import clamd

    ANTIVIRUS_AVAILABLE = True
except ImportError:
    ANTIVIRUS_AVAILABLE = False


async def scan_file_for_viruses(file_content: bytes) -> bool:
    """Проверка файла на вирусы с помощью ClamAV."""
    if not ANTIVIRUS_AVAILABLE:
        return True

    try:
        cd = clamd.ClamdNetworkSocket(
            Constants.CLAMAV_HOST,
            Constants.CLAMAV_PORT,
        )
        scan_result = cd.instream(io.BytesIO(file_content))

        if scan_result['stream'][0] == 'FOUND':
            logger.warning(
                f'Virus detected in uploaded file: {scan_result["stream"][1]}',
            )
            return False
        return True
    except Exception as e:
        logger.error(f'Antivirus check failed: {e}')
        return True


def validate_file_extension(filename: str) -> bool:
    """Проверка расширения файла."""
    file_extension = os.path.splitext(filename)[1].lower()
    return file_extension in Constants.ALLOWED_EXTENSIONS


@router.get(
    '/{media_id}',
    summary=Descriptions.GET_MEDIA_SUMMARY,
    description=Descriptions.GET_MEDIA_DESCRIPTION,
    responses={
        Constants.HTTP_200_OK: {'content': {'image/jpeg': {}}},
        Constants.HTTP_404_NOT_FOUND: {'description': 'Медиафайл не найден'},
        Constants.HTTP_422_UNPROCESSABLE_ENTITY: {
            'description': 'Ошибка валидации данных',
        },
    },
)
async def get_media(
    media_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
) -> FileResponse:
    """Получить медиафайл по ID. Доступно всем, включая неавторизованных."""
    media = await media_crud.get_by_id(media_id, session)

    if not media:
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Messages.MEDIA_NOT_FOUND_MSG,
        )

    file_path = Path(media.image_path)
    if not file_path.exists():
        raise HTTPException(
            status_code=Constants.HTTP_404_NOT_FOUND,
            detail=Messages.MEDIA_FILE_NOT_FOUND_MSG,
        )

    return FileResponse(
        file_path,
        media_type='image/jpeg',
        filename=f'{media.id}.jpg',
    )


@router.post(
    '/',
    response_model=MediaResponse,
    status_code=Constants.HTTP_200_OK,
    summary=Descriptions.UPLOAD_MEDIA_SUMMARY,
    description=Descriptions.UPLOAD_MEDIA_DESCRIPTION,
    responses={
        Constants.HTTP_200_OK: {'description': 'Успешно'},
        Constants.HTTP_400_BAD_REQUEST: {
            'description': 'Ошибка в параметрах запроса',
        },
        Constants.HTTP_401_UNAUTHORIZED: {
            'description': 'Неавторизированный пользователь',
        },
        Constants.HTTP_403_FORBIDDEN: {'description': 'Доступ запрещен'},
        Constants.HTTP_422_UNPROCESSABLE_ENTITY: {
            'description': 'Ошибка сохранения файла',
        },
    },
)
async def upload_media(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(admin_or_manager),
) -> MediaResponse:
    """Загрузить медиафайл. Только для администраторов и менеджеров."""
    # 1. Проверка типа содержимого
    if file.content_type not in Constants.ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=(
                'Неподдерживаемый тип файла. Разрешены: '
                f'{", ".join(Constants.ALLOWED_CONTENT_TYPES)}'
            ),
        )

    # 2. Проверка расширения файла
    if not validate_file_extension(file.filename):
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=(
                'Неподдерживаемое расширение файла. Разрешены: '
                f'{", ".join(Constants.ALLOWED_EXTENSIONS)}'
            ),
        )

    # Чтение содержимого файла
    contents = await file.read()

    # 3. Проверка размера файла
    if len(contents) > Constants.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=(
                'Размер файла превышает максимально допустимый '
                f'({Constants.MAX_FILE_SIZE} байт)'
            ),
        )

    # 4. Антивирусная проверка
    if not await scan_file_for_viruses(contents):
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=Messages.VIRUS_DETECTED_MSG,
        )

    # 5. Дополнительная проверка через ImageProcessor
    if not ImageProcessor.validate_content_type(file.content_type):
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=Messages.INVALID_FILE_TYPE_MSG,
        )

    if not ImageProcessor.validate_image_size(
        len(contents),
        Constants.MAX_FILE_SIZE,
    ):
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=Messages.FILE_TOO_LARGE_MSG,
        )

    try:
        jpg_contents = await ImageProcessor.convert_to_jpg(
            contents,
            file.filename,
        )
    except Exception:
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=Messages.IMAGE_PROCESSING_ERROR_MSG,
        )

    unique_filename = f'{uuid.uuid4()}.jpg'
    file_path = MEDIA_DIR / unique_filename

    try:
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(jpg_contents)

        media_create = MediaCreate(image_path=str(file_path))
        media = await media_crud.create_media(media_create, session)

        return MediaResponse(media_id=media.id)

    except Exception as e:
        logger.error(f'Error saving media file: {e}')
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(
            status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=Messages.FILE_SAVE_ERROR_MSG,
        )

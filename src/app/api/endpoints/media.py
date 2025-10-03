import os
import uuid

import aiofiles
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Constants, Descriptions, Messages
from app.core.db import get_async_session
from app.core.image_processor import ImageProcessor
from app.core.user import admin_or_manager
from app.crud.media import media_crud
from app.models.user import User
from app.schemas.media import MediaCreate, MediaResponse

router = APIRouter()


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

    file_path = media.file_path
    if not os.path.exists(file_path):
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
    if not ImageProcessor.validate_content_type(file.content_type):
        raise HTTPException(
            status_code=Constants.HTTP_400_BAD_REQUEST,
            detail=Messages.INVALID_FILE_TYPE_MSG,
        )

    contents = await file.read()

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
    file_path = os.path.join(Constants.MEDIA_DIR, unique_filename)

    try:
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(jpg_contents)

        media_create = MediaCreate(
            original_filename=file.filename,
            content_type='image/jpeg',
            file_size=len(jpg_contents),
            file_path=file_path,
        )

        media = await media_crud.create_media(media_create, session)
        return MediaResponse(media_id=media.id)

    except Exception:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=Constants.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=Messages.FILE_SAVE_ERROR_MSG,
        )

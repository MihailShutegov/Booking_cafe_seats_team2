import io

from PIL import Image
from fastapi import HTTPException

from app.core.constants import Constants, Messages


class ImageProcessor:
    """Класс для обработки и валидации изображений.

    Предоставляет статические методы для конвертации изображений в JPG формат,
    проверки размера файла и валидации MIME-типов.
    """

    @staticmethod
    async def convert_to_jpg(
        file_content: bytes,
        original_filename: str,
    ) -> bytes:
        """Конвертирует изображение в JPG формат."""
        try:
            image = Image.open(io.BytesIO(file_content))

            if image.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                if image.mode == 'P':
                    image = image.convert('RGBA')
                background.paste(
                    image,
                    mask=image.split()[-1] if image.mode == 'RGBA' else None,
                )
                image = background
            else:
                image = image.convert('RGB')

            output = io.BytesIO()
            image.save(output, format='JPEG', quality=85)
            return output.getvalue()

        except Exception:
            raise HTTPException(
                status_code=Constants.HTTP_400_BAD_REQUEST,
                detail=Messages.IMAGE_PROCESSING_ERROR_MSG,
            )

    @staticmethod
    def validate_image_size(
        file_size: int,
        max_size: int = Constants.MAX_FILE_SIZE,
    ) -> bool:
        """Проверяет размер файла."""
        return file_size <= max_size

    @staticmethod
    def validate_content_type(content_type: str) -> bool:
        """Проверяет допустимый тип файла."""
        return content_type in Constants.ALLOWED_CONTENT_TYPES

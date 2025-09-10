import os
import uuid
from pathlib import Path
from typing import Optional
from PIL import Image
import boto3
from botocore.exceptions import ClientError

from app.core.config import settings


class FileService:
    def __init__(self):
        self.s3_client = None
        if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )

    async def upload_issue_image(self, file, issue_id: int) -> str:
        """Upload and optimize issue image."""
        # Generate unique filename
        file_extension = Path(file.filename).suffix.lower()
        unique_filename = f"issues/{issue_id}/{uuid.uuid4()}{file_extension}"
        
        # Process and optimize image
        processed_image = await self._process_image(file)
        
        if settings.USE_S3_STORAGE and self.s3_client:
            # Upload to S3
            return await self._upload_to_s3(processed_image, unique_filename)
        else:
            # Save to local storage
            return await self._save_to_local(processed_image, unique_filename)

    async def upload_user_avatar(self, file, user_id: int) -> str:
        """Upload and optimize user avatar."""
        file_extension = Path(file.filename).suffix.lower()
        unique_filename = f"avatars/{user_id}/{uuid.uuid4()}{file_extension}"
        
        # Process and optimize avatar (square crop)
        processed_image = await self._process_avatar(file)
        
        if settings.USE_S3_STORAGE and self.s3_client:
            return await self._upload_to_s3(processed_image, unique_filename)
        else:
            return await self._save_to_local(processed_image, unique_filename)

    async def _process_image(self, file) -> bytes:
        """Process and optimize image."""
        image = Image.open(file.file)
        
        # Convert to RGB if necessary
        if image.mode in ('RGBA', 'LA'):
            background = Image.new('RGB', image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
            image = background
        
        # Resize if too large
        max_size = (1920, 1080)
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Save optimized image
        output = io.BytesIO()
        image.save(output, format='JPEG', quality=85, optimize=True)
        output.seek(0)
        
        return output.getvalue()

    async def _process_avatar(self, file) -> bytes:
        """Process and optimize avatar (square crop)."""
        image = Image.open(file.file)
        
        # Convert to RGB
        if image.mode in ('RGBA', 'LA'):
            background = Image.new('RGB', image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
            image = background
        
        # Crop to square
        width, height = image.size
        size = min(width, height)
        left = (width - size) // 2
        top = (height - size) // 2
        right = left + size
        bottom = top + size
        
        image = image.crop((left, top, right, bottom))
        
        # Resize to standard avatar size
        avatar_size = (200, 200)
        image = image.resize(avatar_size, Image.Resampling.LANCZOS)
        
        # Save optimized avatar
        output = io.BytesIO()
        image.save(output, format='JPEG', quality=90, optimize=True)
        output.seek(0)
        
        return output.getvalue()

    async def _upload_to_s3(self, image_data: bytes, key: str) -> str:
        """Upload to S3."""
        try:
            self.s3_client.put_object(
                Bucket=settings.S3_BUCKET_NAME,
                Key=key,
                Body=image_data,
                ContentType='image/jpeg',
                ACL='public-read'
            )
            
            return f"https://{settings.S3_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"
        except ClientError as e:
            raise Exception(f"Failed to upload to S3: {str(e)}")

    async def _save_to_local(self, image_data: bytes, filename: str) -> str:
        """Save to local storage."""
        upload_dir = Path(settings.UPLOAD_DIR) / filename
        upload_dir.parent.mkdir(parents=True, exist_ok=True)
        
        with open(upload_dir, 'wb') as f:
            f.write(image_data)
        
        return f"/uploads/{filename}"

    async def delete_file(self, file_url: str) -> bool:
        """Delete file from storage."""
        if settings.USE_S3_STORAGE and self.s3_client:
            # Extract key from S3 URL
            key = file_url.split(f"{settings.S3_BUCKET_NAME}.s3")[1].split('/', 1)[1]
            try:
                self.s3_client.delete_object(Bucket=settings.S3_BUCKET_NAME, Key=key)
                return True
            except ClientError:
                return False
        else:
            # Delete local file
            file_path = Path(settings.UPLOAD_DIR) / file_url.replace('/uploads/', '')
            if file_path.exists():
                file_path.unlink()
                return True
        return False
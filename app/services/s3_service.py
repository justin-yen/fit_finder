import uuid
from datetime import datetime

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from app.core.config import get_settings
from app.core.exceptions import S3UploadError

settings = get_settings()


class S3Service:
    """Service for interacting with AWS S3."""

    def __init__(self):
        self.s3_client = boto3.client(
            "s3",
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region,
            config=Config(signature_version="s3v4"),
        )
        self.bucket_name = settings.s3_bucket_name
        self.presigned_url_expiry = settings.s3_presigned_url_expiry

    def generate_presigned_upload_url(
        self,
        file_name: str,
        content_type: str = "image/jpeg",
    ) -> tuple[str, str]:
        """
        Generate a presigned URL for uploading a file to S3.

        Args:
            file_name: Original file name
            content_type: MIME type of the file

        Returns:
            Tuple of (presigned_url, file_key)
        """
        # Generate unique file key
        file_extension = file_name.split(".")[-1] if "." in file_name else "jpg"
        date_prefix = datetime.utcnow().strftime("%Y/%m/%d")
        unique_id = uuid.uuid4().hex
        file_key = f"uploads/{date_prefix}/{unique_id}.{file_extension}"

        try:
            presigned_url = self.s3_client.generate_presigned_url(
                "put_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": file_key,
                    "ContentType": content_type,
                },
                ExpiresIn=self.presigned_url_expiry,
            )
            return presigned_url, file_key
        except ClientError as e:
            raise S3UploadError(f"Failed to generate presigned URL: {e}")

    def get_public_url(self, file_key: str) -> str:
        """
        Get the public URL for a file in S3.

        Args:
            file_key: The S3 key of the file

        Returns:
            Public URL of the file
        """
        return f"https://{self.bucket_name}.s3.{settings.aws_region}.amazonaws.com/{file_key}"

    def generate_presigned_download_url(self, file_key: str) -> str:
        """
        Generate a presigned URL for downloading a file from S3.

        Args:
            file_key: The S3 key of the file

        Returns:
            Presigned download URL
        """
        try:
            presigned_url = self.s3_client.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": file_key,
                },
                ExpiresIn=self.presigned_url_expiry,
            )
            return presigned_url
        except ClientError as e:
            raise S3UploadError(f"Failed to generate download URL: {e}")


# Singleton instance
_s3_service: S3Service | None = None


def get_s3_service() -> S3Service:
    """Get or create S3 service singleton."""
    global _s3_service
    if _s3_service is None:
        _s3_service = S3Service()
    return _s3_service

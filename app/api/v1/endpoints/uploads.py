from fastapi import APIRouter, Query

from app.schemas import PresignedUrlResponse
from app.services.s3_service import get_s3_service

router = APIRouter()


@router.get("/presigned-url", response_model=PresignedUrlResponse)
async def get_presigned_upload_url(
    file_name: str = Query(..., description="Name of the file to upload"),
    content_type: str = Query("image/jpeg", description="MIME type of the file"),
) -> PresignedUrlResponse:
    """
    Generate a presigned URL for uploading an image to S3.

    The client should use this URL to upload the image directly to S3
    before submitting a search request.
    """
    s3_service = get_s3_service()
    upload_url, file_key = s3_service.generate_presigned_upload_url(
        file_name=file_name,
        content_type=content_type,
    )

    return PresignedUrlResponse(
        upload_url=upload_url,
        file_key=file_key,
        expires_in=s3_service.presigned_url_expiry,
    )

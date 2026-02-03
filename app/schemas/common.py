from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Health check response schema."""

    status: str = "ok"
    version: str = "0.1.0"


class ErrorResponse(BaseModel):
    """Standard error response schema."""

    detail: str
    error_code: str | None = None


class PresignedUrlResponse(BaseModel):
    """Response schema for presigned URL request."""

    upload_url: str
    file_key: str
    expires_in: int

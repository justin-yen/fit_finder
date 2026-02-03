from unittest.mock import patch

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_presigned_url(client: AsyncClient):
    """Test getting a presigned upload URL."""
    with patch("app.services.s3_service.S3Service.generate_presigned_upload_url") as mock_s3:
        mock_s3.return_value = (
            "https://test-bucket.s3.amazonaws.com/uploads/test.jpg?signature=xxx",
            "uploads/2024/01/01/abc123.jpg",
        )

        response = await client.get(
            "/api/v1/uploads/presigned-url",
            params={"file_name": "test.jpg"},
        )

        assert response.status_code == 200
        data = response.json()
        assert "upload_url" in data
        assert "file_key" in data
        assert "expires_in" in data


@pytest.mark.asyncio
async def test_get_presigned_url_missing_filename(client: AsyncClient):
    """Test that file_name is required."""
    response = await client.get("/api/v1/uploads/presigned-url")
    assert response.status_code == 422  # Validation error

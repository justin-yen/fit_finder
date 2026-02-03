import os
from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import ASGITransport, AsyncClient

# Set test environment variables before importing app
os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost:5432/test")
os.environ.setdefault("AWS_ACCESS_KEY_ID", "test")
os.environ.setdefault("AWS_SECRET_ACCESS_KEY", "test")
os.environ.setdefault("AWS_REGION", "us-east-1")
os.environ.setdefault("S3_BUCKET_NAME", "test-bucket")
os.environ.setdefault("GEMINI_API_KEY", "test")
os.environ.setdefault("SERPAPI_API_KEY", "test")

from app.db.session import get_db
from app.main import app


async def mock_get_db() -> AsyncGenerator[AsyncMock, None]:
    """Mock database session that returns None for queries."""
    mock_session = AsyncMock()
    # Mock the execute method to return a result with no data
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = mock_result
    yield mock_session


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """Async test client for the FastAPI application."""
    # Override the database dependency with a mock
    app.dependency_overrides[get_db] = mock_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac
    # Clean up the override
    app.dependency_overrides.clear()

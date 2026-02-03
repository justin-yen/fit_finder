# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -e ".[dev]"

# Run development server
uvicorn app.main:app --reload

# Run all tests
pytest

# Run single test file
pytest tests/test_health.py

# Run single test
pytest tests/test_health.py::test_health_check -v

# Lint and format
ruff check .
ruff format .

# Database migrations
alembic upgrade head                              # Apply migrations
alembic revision --autogenerate -m "description"  # Create new migration
```

## Architecture

This is a FastAPI backend for outfit recognition and product matching. The search pipeline flow:

1. Client uploads image to S3 via presigned URL (`/uploads/presigned-url`)
2. Client submits S3 image URL to `POST /search`
3. `SearchOrchestrator` calls Gemini (single API call):
   - Gemini Vision analyzes image → identifies clothing items
   - Gemini uses Google Search grounding → finds matching products with real URLs
   - Returns clothing items with product matches in one response
4. Results persisted to PostgreSQL, returned to client

### Key Components

- **`app/services/search_orchestrator.py`**: Core pipeline logic - calls Gemini and persists results
- **`app/external/gemini_client.py`**: Gemini Vision client with Google Search grounding for product matching
- **`app/models/`**: SQLAlchemy models with relationships: `OutfitSearch` → `ClothingItem` → `ProductMatch`
- **`app/core/config.py`**: Pydantic Settings loads all env vars, cached via `@lru_cache`

### Database

Uses async SQLAlchemy with asyncpg. Session management in `app/db/session.py`. All models use UUID primary keys and include `created_at`/`updated_at` timestamps.

### API Structure

All endpoints under `/api/v1/`. Router aggregation in `app/api/v1/router.py`. Each endpoint module has its own router instance.

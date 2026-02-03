# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-02-02

### Changed

- **Simplified to Gemini-Only Architecture**
  - Removed SerpAPI and Bing clients - Gemini now handles both outfit analysis AND product search
  - Single API call to Gemini with Google Search grounding for real product URLs
  - Upgraded to `gemini-2.0-flash` model with increased token limit (8192)

- **Updated Search Pipeline**
  - Gemini prompt now requests product matches with real URLs, prices, and retailer info
  - Each clothing item includes 3-5 product matches directly in Gemini response
  - Removed parallel SerpAPI/Bing search tasks - all done in one Gemini call

### Added

- `GEMINI` value to `MatchSource` enum for product match source tracking
- Enhanced Gemini prompt requesting structured product data:
  - `product_name`, `brand`, `price`, `product_url`
  - `product_image_url`, `retailer`, `match_type`, `confidence_score`

### Removed

- `app/external/serpapi_client.py` - SerpAPI client no longer needed
- `tests/test_serpapi_client.py` - Tests for removed client
- SerpAPI and Bing dependencies from `SearchOrchestrator`

### Technical Details

- Simplified architecture: one Gemini call replaces multiple API integrations
- Google Search grounding provides real, up-to-date product URLs
- Reduced latency by eliminating sequential/parallel external API calls

## [0.1.0] - 2025-02-01

### Added

- **Project Setup**
  - Python 3.11+ FastAPI project structure
  - `pyproject.toml` with all dependencies
  - `.env.example` with required environment variables
  - `.gitignore` for Python projects

- **Core Configuration**
  - Pydantic Settings for environment variable management (`app/core/config.py`)
  - Custom exception classes for error handling (`app/core/exceptions.py`)

- **Database Layer**
  - Async SQLAlchemy session factory with asyncpg (`app/db/session.py`)
  - SQLAlchemy models:
    - `OutfitSearch` - tracks search requests and status
    - `ClothingItem` - individual clothing items detected in outfits
    - `ProductMatch` - product matches found for clothing items
  - Alembic migrations setup with initial schema migration

- **API Endpoints**
  - `GET /api/v1/health` - health check endpoint
  - `GET /api/v1/uploads/presigned-url` - generate S3 presigned upload URLs
  - `POST /api/v1/search` - submit image for outfit analysis and product search
  - `GET /api/v1/search/{id}` - retrieve search results by ID

- **External API Clients**
  - Google Gemini Vision client for outfit analysis (`app/external/gemini_client.py`)
  - SerpAPI client for Google Lens product search (`app/external/serpapi_client.py`)
  - Bing Visual Search client as fallback (`app/external/bing_client.py`)

- **Services**
  - S3 service for presigned URL generation (`app/services/s3_service.py`)
  - Search orchestrator for coordinating the full search pipeline (`app/services/search_orchestrator.py`)

- **Pydantic Schemas**
  - Request/response schemas for all API endpoints
  - `SearchRequest`, `SearchResponse`, `ClothingItemResponse`, `ProductMatchResponse`
  - `PresignedUrlResponse`, `HealthResponse`

- **Testing & Documentation**
  - Pytest configuration with async support
  - Basic tests for health, uploads, and search endpoints
  - README.md with setup instructions and API documentation

### Technical Details

- Async-first architecture using FastAPI and SQLAlchemy async
- Direct S3 uploads via presigned URLs (reduces server load)
- Parallel product searches for multiple clothing items
- Fallback strategy: Google Lens first, Bing if no results
- CORS middleware configured for cross-origin requests

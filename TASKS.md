# Fit Finder Backend - Task Tracker

## Phase 1: Project Foundation

### Step 1: Project Setup
- [ ] Create directory structure (`app/`, `tests/`, subdirectories)
- [ ] Create `pyproject.toml` with all dependencies
- [ ] Create `.env.example` with placeholder values
- [ ] Create `.gitignore` for Python projects
- [ ] Initialize git repository

### Step 2: Core Configuration
- [ ] Create `app/__init__.py`
- [ ] Implement `app/core/__init__.py`
- [ ] Implement `app/core/config.py` (Pydantic Settings for env vars)
- [ ] Implement `app/core/exceptions.py` (custom exception classes)

### Step 3: Database Layer
- [ ] Implement `app/db/__init__.py`
- [ ] Implement `app/db/session.py` (async SQLAlchemy engine + session)
- [ ] Create `app/models/__init__.py`
- [ ] Create `app/models/base.py` (SQLAlchemy base + mixins)
- [ ] Create `app/models/outfit_search.py`
- [ ] Create `app/models/clothing_item.py`
- [ ] Create `app/models/product_match.py`
- [ ] Set up Alembic (`alembic init`)
- [ ] Configure `alembic.ini` for async
- [ ] Create initial migration

---

## Phase 2: API Foundation

### Step 4: Pydantic Schemas
- [ ] Create `app/schemas/__init__.py`
- [ ] Create `app/schemas/common.py` (shared schemas)
- [ ] Create `app/schemas/search.py` (request/response schemas)

### Step 5: S3 Service
- [ ] Create `app/services/__init__.py`
- [ ] Implement `app/services/s3_service.py` (presigned URL generation)

### Step 6: Basic API Structure
- [ ] Create `app/api/__init__.py`
- [ ] Create `app/api/v1/__init__.py`
- [ ] Create `app/api/v1/deps.py` (dependencies: db session)
- [ ] Create `app/api/v1/endpoints/__init__.py`
- [ ] Implement `app/api/v1/endpoints/health.py`
- [ ] Implement `app/api/v1/endpoints/uploads.py` (presigned URL endpoint)
- [ ] Create `app/api/v1/router.py` (aggregate routes)
- [ ] Create `app/api/errors.py` (exception handlers)

---

## Phase 3: External API Integrations

### Step 7: Gemini Client
- [ ] Create `app/external/__init__.py`
- [ ] Implement `app/external/gemini_client.py`
- [ ] Define outfit analysis prompt
- [ ] Parse Gemini response into structured data

### Step 8: Reverse Image Search Clients
- [ ] Implement `app/external/serpapi_client.py` (Google Lens)
- [ ] Implement `app/external/bing_client.py` (fallback)
- [ ] Normalize results to common `ProductSearchResult` format

---

## Phase 4: Search Pipeline

### Step 9: Search Orchestrator
- [ ] Implement `app/services/search_orchestrator.py`
- [ ] Create search record (status=processing)
- [ ] Call Gemini for outfit analysis
- [ ] Parse clothing items from Gemini response
- [ ] Run parallel reverse image searches per item
- [ ] Apply fallback logic (Lens → Bing)
- [ ] Aggregate and rank results by confidenceYes clear context and auto-accept edits and start working on 
- [ ] Persist results to database
- [ ] Handle errors gracefully

### Step 10: Search Endpoints
- [ ] Implement `POST /api/v1/search` in `app/api/v1/endpoints/search.py`
- [ ] Implement `GET /api/v1/search/{id}` for retrieving results
- [ ] Wire up to router

---

## Phase 5: Main Application

### Step 11: FastAPI Application
- [ ] Implement `app/main.py` (app factory)
- [ ] Configure CORS middleware
- [ ] Register exception handlers
- [ ] Include API router
- [ ] Add lifespan events (startup/shutdown)

### Step 12: Dependencies & Wiring
- [ ] Implement `app/dependencies.py` (shared FastAPI dependencies)
- [ ] Wire up service dependencies (Gemini, SerpAPI, S3)

---

## Phase 6: Testing & Documentation

### Step 13: Testing
- [ ] Create `tests/conftest.py` (pytest fixtures)
- [ ] Write unit tests for Gemini client
- [ ] Write unit tests for search orchestrator
- [ ] Write integration tests for search endpoint
- [ ] Test with sample outfit images

### Step 14: Documentation
- [ ] Create `README.md` with:
  - Project overview
  - Setup instructions
  - Environment variables
  - API documentation
  - Running locally
- [ ] Verify OpenAPI docs at `/docs`

---

## API Keys Setup (User Action Required)
- [ ] Create Supabase project and get DATABASE_URL
- [ ] Create AWS S3 bucket and get credentials
- [ ] Get Google Gemini API key from Google AI Studio
- [ ] Get SerpAPI key from serpapi.com

---

## Progress Summary

| Phase | Status | Tasks |
|-------|--------|-------|
| 1. Project Foundation | Not Started | 0/15 |
| 2. API Foundation | Not Started | 0/12 |
| 3. External APIs | Not Started | 0/6 |
| 4. Search Pipeline | Not Started | 0/11 |
| 5. Main Application | Not Started | 0/6 |
| 6. Testing & Docs | Not Started | 0/6 |

**Total Progress: 0/56 tasks completed**

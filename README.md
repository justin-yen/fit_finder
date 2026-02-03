# Fit Finder Backend

A Python/FastAPI backend for the Fit Finder outfit recognition app. Analyzes outfit images using Google Gemini Vision and finds matching products using Google Lens (via SerpAPI).

## Features

- **Image Upload**: Direct S3 uploads via presigned URLs
- **AI Analysis**: Clothing item detection using Google Gemini Vision
- **Product Search**: Find matching products using Google Lens (SerpAPI) with Bing fallback
- **Async Architecture**: Built with FastAPI and async SQLAlchemy

## Tech Stack

- **Framework**: Python 3.11+ / FastAPI
- **Database**: PostgreSQL (Supabase) via asyncpg
- **Storage**: AWS S3
- **AI**: Google Gemini Vision API
- **Search**: SerpAPI (Google Lens), Bing Visual Search (fallback)

## Project Structure

```
fit_finder/
├── app/
│   ├── main.py                    # FastAPI entry point
│   ├── dependencies.py            # Shared dependencies
│   ├── core/
│   │   ├── config.py              # Pydantic Settings
│   │   └── exceptions.py          # Custom exceptions
│   ├── api/v1/
│   │   ├── router.py              # Route aggregator
│   │   └── endpoints/
│   │       ├── health.py          # GET /health
│   │       ├── uploads.py         # GET /uploads/presigned-url
│   │       └── search.py          # POST /search, GET /search/{id}
│   ├── models/                    # SQLAlchemy models
│   ├── schemas/                   # Pydantic schemas
│   ├── services/                  # Business logic
│   ├── external/                  # API clients
│   └── db/                        # Database session & migrations
├── tests/
├── pyproject.toml
└── README.md
```

## Setup

### 1. Prerequisites

- Python 3.11+
- PostgreSQL database (Supabase recommended)
- AWS S3 bucket
- API keys for Gemini and SerpAPI

### 2. Install Dependencies

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

### 3. Configure Environment

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Required environment variables:

```bash
# Database (Supabase)
DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT].supabase.co:6543/postgres

# AWS S3
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1
S3_BUCKET_NAME=fit-finder-images

# APIs
GEMINI_API_KEY=your_gemini_key
SERPAPI_API_KEY=your_serpapi_key

# Optional
BING_API_KEY=your_bing_key  # Fallback search
```

### 4. Run Database Migrations

```bash
alembic upgrade head
```

### 5. Start the Server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/health` | Health check |
| `GET` | `/api/v1/uploads/presigned-url?file_name=image.jpg` | Get S3 upload URL |
| `POST` | `/api/v1/search` | Submit image for analysis |
| `GET` | `/api/v1/search/{id}` | Get search results |

### API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Usage Example

### 1. Get a Presigned Upload URL

```bash
curl "http://localhost:8000/api/v1/uploads/presigned-url?file_name=outfit.jpg"
```

Response:
```json
{
  "upload_url": "https://bucket.s3.amazonaws.com/...",
  "file_key": "uploads/2024/01/01/abc123.jpg",
  "expires_in": 3600
}
```

### 2. Upload Image to S3

```bash
curl -X PUT -T outfit.jpg \
  -H "Content-Type: image/jpeg" \
  "https://bucket.s3.amazonaws.com/..."
```

### 3. Submit Search Request

```bash
curl -X POST "http://localhost:8000/api/v1/search" \
  -H "Content-Type: application/json" \
  -d '{"image_url": "https://bucket.s3.amazonaws.com/uploads/..."}'
```

Response:
```json
{
  "id": "uuid",
  "status": "completed",
  "total_items_found": 3,
  "clothing_items": [
    {
      "category": "shirt",
      "description": "White Oxford button-down shirt",
      "product_matches": [
        {
          "product_name": "Classic Oxford Shirt",
          "brand": "J.Crew",
          "price": "$89.50",
          "product_url": "https://...",
          "confidence_score": 0.85
        }
      ]
    }
  ]
}
```

## Running Tests

```bash
pytest
```

## Development

### Code Formatting

```bash
ruff check .
ruff format .
```

### Creating Migrations

```bash
alembic revision --autogenerate -m "Description of changes"
alembic upgrade head
```

## Architecture Notes

- **Synchronous Processing**: Search operations are synchronous (~10-30s). For high traffic, consider adding a task queue (Celery/Redis).
- **Direct S3 Upload**: Clients upload directly to S3 via presigned URLs, reducing server load.
- **Fallback Strategy**: Google Lens (SerpAPI) is the primary search engine; Bing is used only if no results are found.
- **No Authentication**: MVP version doesn't require user authentication.

## License

MIT

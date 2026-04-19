# Movie Catalog API

A Netflix-inspired REST API demonstrating **CI/CD**, **Software Testing**, and **Docker** integration — built with FastAPI.

## Features

- Full CRUD operations for movies
- Filtering by genre and rating
- Catalog statistics endpoint
- Health-check endpoint for container orchestration
- Comprehensive test suite with pytest
- Multi-stage Docker build
- GitHub Actions CI/CD pipeline

## Tech Stack

| Component | Technology |
|-----------|------------|
| Framework | FastAPI (Python 3.11) |
| Testing   | pytest + pytest-cov |
| Containerization | Docker (multi-stage build) |
| Orchestration | Docker Compose |
| CI/CD     | GitHub Actions |

## Quick Start

### Option 1: Run locally
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Option 2: Run with Docker
```bash
docker-compose up --build
```

Open `http://localhost:8000/docs` for the interactive Swagger UI.

## Running Tests

```bash
pytest --cov=app --cov-report=term
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/`              | Service info |
| GET    | `/health`        | Health check |
| POST   | `/movies`        | Create a movie |
| GET    | `/movies`        | List movies (with optional filters) |
| GET    | `/movies/{id}`   | Fetch movie by ID |
| DELETE | `/movies/{id}`   | Delete movie |
| GET    | `/stats`         | Catalog statistics |

## CI/CD Pipeline

Three stages triggered on every push/PR:

1. **Test** — runs pytest with coverage reporting
2. **Lint** — checks code quality with flake8 and black
3. **Docker** — builds and smoke-tests the Docker image (main branch only)

## Project Structure

```
movie-catalog-api/
├── .github/workflows/ci.yml    # CI/CD pipeline
├── app/
│   ├── __init__.py
│   └── main.py                 # FastAPI application
├── tests/
│   ├── __init__.py
│   └── test_main.py            # pytest test suite
├── Dockerfile                  # Multi-stage container build
├── docker-compose.yml          # Local orchestration
├── requirements.txt
├── pytest.ini
└── README.md
```

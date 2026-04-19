"""
Movie Catalog API - A Netflix-inspired REST API
Demonstrates CI/CD, Docker, and Software Testing tools.
"""
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timezone

app = FastAPI(
    title="Movie Catalog API",
    description="A Netflix-style movie catalog service",
    version="1.0.0",
)


class MovieCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    genre: str = Field(..., min_length=1, max_length=50)
    release_year: int = Field(..., ge=1888, le=2100)
    rating: float = Field(..., ge=0.0, le=10.0)
    description: Optional[str] = Field(None, max_length=1000)


class Movie(MovieCreate):
    id: int
    created_at: datetime


# In-memory "database" for demonstration purposes
movies_db: dict = {}
counter = {"id": 0}


@app.get("/")
def read_root():
    return {
        "service": "Movie Catalog API",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health")
def health_check():
    """Health check endpoint used by Docker and CI pipelines."""
    return {"status": "healthy"}


@app.post("/movies", response_model=Movie, status_code=status.HTTP_201_CREATED)
def create_movie(movie: MovieCreate):
    counter["id"] += 1
    new_movie = Movie(
        id=counter["id"],
        created_at=datetime.now(timezone.utc),
        **movie.model_dump(),
    )
    movies_db[new_movie.id] = new_movie
    return new_movie


@app.get("/movies", response_model=List[Movie])
def list_movies(genre: Optional[str] = None, min_rating: Optional[float] = None):
    results = list(movies_db.values())
    if genre:
        results = [m for m in results if m.genre.lower() == genre.lower()]
    if min_rating is not None:
        results = [m for m in results if m.rating >= min_rating]
    return results


@app.get("/movies/{movie_id}", response_model=Movie)
def get_movie(movie_id: int):
    if movie_id not in movies_db:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movies_db[movie_id]


@app.delete("/movies/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(movie_id: int):
    if movie_id not in movies_db:
        raise HTTPException(status_code=404, detail="Movie not found")
    del movies_db[movie_id]
    return None


@app.get("/stats")
def stats():
    """Aggregated catalog statistics."""
    if not movies_db:
        return {"total_movies": 0, "average_rating": 0, "genres": []}
    ratings = [m.rating for m in movies_db.values()]
    genres = list({m.genre for m in movies_db.values()})
    return {
        "total_movies": len(movies_db),
        "average_rating": round(sum(ratings) / len(ratings), 2),
        "genres": sorted(genres),
    }

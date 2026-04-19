"""
Test suite for Movie Catalog API.
Demonstrates pytest unit and integration testing.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app, movies_db, counter


@pytest.fixture(autouse=True)
def reset_db():
    """Reset the in-memory DB before every test to ensure isolation."""
    movies_db.clear()
    counter["id"] = 0
    yield
    movies_db.clear()
    counter["id"] = 0


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_movie():
    return {
        "title": "The Matrix",
        "genre": "Sci-Fi",
        "release_year": 1999,
        "rating": 8.7,
        "description": "A hacker discovers reality is a simulation.",
    }


# -------- Health & root --------
def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "Movie Catalog API"


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


# -------- Create --------
def test_create_movie_success(client, sample_movie):
    response = client.post("/movies", json=sample_movie)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "The Matrix"
    assert data["id"] == 1
    assert "created_at" in data


def test_create_movie_invalid_rating(client, sample_movie):
    sample_movie["rating"] = 15.0  # out of 0-10 range
    response = client.post("/movies", json=sample_movie)
    assert response.status_code == 422


def test_create_movie_invalid_year(client, sample_movie):
    sample_movie["release_year"] = 1800  # before cinema existed
    response = client.post("/movies", json=sample_movie)
    assert response.status_code == 422


def test_create_movie_missing_field(client):
    response = client.post("/movies", json={"title": "Incomplete"})
    assert response.status_code == 422


# -------- Read --------
def test_get_movie_by_id(client, sample_movie):
    create_resp = client.post("/movies", json=sample_movie)
    movie_id = create_resp.json()["id"]
    response = client.get(f"/movies/{movie_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "The Matrix"


def test_get_nonexistent_movie(client):
    response = client.get("/movies/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Movie not found"


def test_list_movies_empty(client):
    response = client.get("/movies")
    assert response.status_code == 200
    assert response.json() == []


def test_list_movies_filter_by_genre(client, sample_movie):
    client.post("/movies", json=sample_movie)
    second = {**sample_movie, "title": "Inception", "genre": "Thriller"}
    client.post("/movies", json=second)

    response = client.get("/movies?genre=Sci-Fi")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "The Matrix"


def test_list_movies_filter_by_rating(client, sample_movie):
    client.post("/movies", json=sample_movie)
    low_rated = {**sample_movie, "title": "Bad Movie", "rating": 3.0}
    client.post("/movies", json=low_rated)

    response = client.get("/movies?min_rating=7.0")
    assert len(response.json()) == 1


# -------- Delete --------
def test_delete_movie(client, sample_movie):
    create_resp = client.post("/movies", json=sample_movie)
    movie_id = create_resp.json()["id"]

    del_resp = client.delete(f"/movies/{movie_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/movies/{movie_id}")
    assert get_resp.status_code == 404


def test_delete_nonexistent_movie(client):
    response = client.delete("/movies/999")
    assert response.status_code == 404


# -------- Stats --------
def test_stats_empty(client):
    response = client.get("/stats")
    assert response.status_code == 200
    assert response.json()["total_movies"] == 0


def test_stats_with_movies(client, sample_movie):
    client.post("/movies", json=sample_movie)
    second = {**sample_movie, "title": "Inception", "rating": 8.8, "genre": "Thriller"}
    client.post("/movies", json=second)

    response = client.get("/stats")
    data = response.json()
    assert data["total_movies"] == 2
    assert data["average_rating"] == 8.75
    assert "Sci-Fi" in data["genres"]
    assert "Thriller" in data["genres"]


# -------- Integration: full workflow --------
def test_full_crud_workflow(client, sample_movie):
    """Integration test covering the full create -> read -> delete lifecycle."""
    create = client.post("/movies", json=sample_movie)
    assert create.status_code == 201
    movie_id = create.json()["id"]

    listing = client.get("/movies")
    assert len(listing.json()) == 1

    fetched = client.get(f"/movies/{movie_id}")
    assert fetched.json()["title"] == sample_movie["title"]

    deleted = client.delete(f"/movies/{movie_id}")
    assert deleted.status_code == 204

    final_list = client.get("/movies")
    assert final_list.json() == []

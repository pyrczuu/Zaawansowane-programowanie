import time

from models.rating import Rating

TS = 1_000_000_000


def test_list_ratings_returns_all_fixtures(client):
    r = client.get("/ratings/")
    assert r.status_code == 200
    assert len(r.json()) == 3


def test_list_ratings_filters(client):
    by_user = client.get("/ratings/", params={"user_id": 1}).json()
    assert len(by_user) == 2
    assert all(x["user_id"] == 1 for x in by_user)

    by_movie = client.get("/ratings/", params={"movie_id": 1}).json()
    assert len(by_movie) == 2
    assert all(x["movie_id"] == 1 for x in by_movie)

    assert client.get("/ratings/", params={"user_id": 999}).json() == []


def test_get_rating_returns_existing_item(client):
    r = client.get("/ratings/1/1")
    assert r.status_code == 200
    assert r.json() == {"user_id": 1, "movie_id": 1, "rating": 4.0, "timestamp": TS}


def test_get_rating_not_found(client):
    assert client.get("/ratings/9/9").status_code == 404
    assert client.get("/ratings/2/2").status_code == 404  # para, której nie ma


def test_create_rating_adds_row_with_server_timestamp(client, count_rows, fetch):
    before = count_rows(Rating)
    t0 = int(time.time())

    r = client.post(
        "/ratings/", json={"user_id": 3, "movie_id": 2, "rating": 4.5}
    )

    assert r.status_code == 201
    body = r.json()
    assert (body["user_id"], body["movie_id"], body["rating"]) == (3, 2, 4.5)
    assert body["timestamp"] >= t0  # timestamp ustawia serwer, nie klient
    assert count_rows(Rating) == before + 1
    assert fetch(Rating, (3, 2)).rating == 4.5


def test_create_rating_duplicate_returns_409(client, count_rows):
    before = count_rows(Rating)
    r = client.post(
        "/ratings/", json={"user_id": 1, "movie_id": 1, "rating": 2.0}
    )
    assert r.status_code == 409
    assert count_rows(Rating) == before


def test_create_rating_unknown_movie_returns_422(client, count_rows):
    before = count_rows(Rating)
    r = client.post(
        "/ratings/", json={"user_id": 1, "movie_id": 999, "rating": 3.0}
    )
    assert r.status_code == 422
    assert count_rows(Rating) == before


def test_create_rating_validation_errors(client, count_rows):
    before = count_rows(Rating)
    bad = [
        {"user_id": 3, "movie_id": 2, "rating": 5.5},   # powyżej 5
        {"user_id": 3, "movie_id": 2, "rating": 0.0},   # poniżej 0.5
        {"user_id": 3, "movie_id": 2, "rating": 3.7},   # nie krok 0.5
        {"user_id": 0, "movie_id": 2, "rating": 3.0},   # user_id < 1
    ]
    for payload in bad:
        assert client.post("/ratings/", json=payload).status_code == 422, payload
    assert count_rows(Rating) == before


def test_update_rating_changes_db_and_timestamp(client, fetch):
    r = client.patch("/ratings/1/1", json={"rating": 2.5})

    assert r.status_code == 200
    assert r.json()["rating"] == 2.5
    assert r.json()["timestamp"] > TS

    row = fetch(Rating, (1, 1))
    assert row.rating == 2.5
    assert row.timestamp > TS


def test_update_rating_not_found(client):
    assert client.patch("/ratings/9/9", json={"rating": 3.0}).status_code == 404


def test_update_rating_validation_error(client, fetch):
    r = client.patch("/ratings/1/1", json={"rating": 9.0})
    assert r.status_code == 422
    assert fetch(Rating, (1, 1)).rating == 4.0  # bez zmian


def test_delete_rating_removes_row(client, count_rows, fetch):
    before = count_rows(Rating)

    r = client.delete("/ratings/1/1")

    assert r.status_code == 204
    assert count_rows(Rating) == before - 1
    assert fetch(Rating, (1, 1)) is None
    assert client.get("/ratings/1/1").status_code == 404


def test_delete_rating_not_found(client):
    assert client.delete("/ratings/9/9").status_code == 404

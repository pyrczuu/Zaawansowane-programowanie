from models.movie import Movie


def test_list_movies_returns_all_fixtures(client):
    r = client.get("/movies/")
    assert r.status_code == 200
    body = r.json()
    assert len(body) == 4
    assert [m["movie_id"] for m in body] == [1, 2, 3, 4]


def test_list_movies_filters_and_pagination(client):
    by_genre = client.get("/movies/", params={"genre": "Comedy"}).json()
    assert {m["movie_id"] for m in by_genre} == {1, 4}

    by_title = client.get("/movies/", params={"title": "toy"}).json()
    assert len(by_title) == 1
    assert by_title[0]["title"] == "Toy Story (1995)"

    page = client.get("/movies/", params={"skip": 1, "limit": 2}).json()
    assert [m["movie_id"] for m in page] == [2, 3]

    assert client.get("/movies/", params={"limit": 0}).status_code == 422


def test_get_movie_returns_existing_item(client):
    r = client.get("/movies/1")
    assert r.status_code == 200
    body = r.json()
    assert body["movie_id"] == 1
    assert body["title"] == "Toy Story (1995)"
    assert "Animation" in body["genres"]


def test_get_movie_not_found(client):
    r = client.get("/movies/999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Movie not found"


def test_create_movie_adds_row(client, count_rows, fetch):
    before = count_rows(Movie)
    payload = {"movie_id": 10, "title": "New Movie (2020)", "genres": "Drama"}

    r = client.post("/movies/", json=payload)

    assert r.status_code == 201
    assert r.json() == payload
    assert count_rows(Movie) == before + 1
    assert fetch(Movie, 10).title == "New Movie (2020)"


def test_create_movie_duplicate_id_returns_409(client, count_rows):
    before = count_rows(Movie)
    r = client.post(
        "/movies/", json={"movie_id": 1, "title": "Dup", "genres": "Drama"}
    )
    assert r.status_code == 409
    assert count_rows(Movie) == before


def test_create_movie_validation_errors(client, count_rows):
    before = count_rows(Movie)
    bad_payloads = [
        {"movie_id": 11, "title": "", "genres": "Drama"},       # pusty tytuł
        {"movie_id": 0, "title": "X", "genres": "Drama"},       # id < 1
        {"title": "X", "genres": "Drama"},                      # brak id
    ]
    for payload in bad_payloads:
        assert client.post("/movies/", json=payload).status_code == 422
    assert count_rows(Movie) == before


def test_update_movie_changes_db(client, fetch):
    r = client.put("/movies/2", json={"title": "Jumanji: Renamed", "genres": "Adventure|Children|Fantasy"})
    assert r.status_code == 200
    assert r.json()["title"] == "Jumanji: Renamed"
    assert r.json()["genres"] == "Adventure|Children|Fantasy"

    row = fetch(Movie, 2)
    assert row.title == "Jumanji: Renamed"
    assert row.genres == "Adventure|Children|Fantasy"


def test_update_movie_not_found(client):
    r = client.put("/movies/999", json={"title": "X", "genres": "Drama"})
    assert r.status_code == 404


def test_delete_movie_without_children(client, count_rows, fetch):
    before = count_rows(Movie)

    r = client.delete("/movies/4")

    assert r.status_code == 204
    assert r.content == b""
    assert count_rows(Movie) == before - 1
    assert fetch(Movie, 4) is None
    assert client.get("/movies/4").status_code == 404


def test_delete_movie_with_children_returns_409(client, count_rows):
    before = count_rows(Movie)
    r = client.delete("/movies/1")
    assert r.status_code == 409
    assert count_rows(Movie) == before


def test_delete_movie_not_found(client):
    assert client.delete("/movies/999").status_code == 404

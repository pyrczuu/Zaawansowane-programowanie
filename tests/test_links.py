from models.link import Link


def test_list_links_returns_all_fixtures(client):
    r = client.get("/links/")
    assert r.status_code == 200
    body = r.json()
    assert len(body) == 2
    assert {l["movie_id"] for l in body} == {1, 2}


def test_get_link_returns_existing_item(client):
    r = client.get("/links/1")
    assert r.status_code == 200
    assert r.json() == {"movie_id": 1, "imdb_id": "0114709", "tmdb_id": "862"}


def test_get_link_not_found(client):
    assert client.get("/links/3").status_code == 404
    assert client.get("/links/999").status_code == 404


def test_create_link_adds_row_and_keeps_leading_zeros(client, count_rows, fetch):
    before = count_rows(Link)
    payload = {"movie_id": 3, "imdb_id": "0113277", "tmdb_id": "949"}

    r = client.post("/links/", json=payload)

    assert r.status_code == 201
    assert r.json() == payload
    assert count_rows(Link) == before + 1
    assert fetch(Link, 3).imdb_id == "0113277"  # zera wiodące zachowane


def test_create_link_duplicate_returns_409(client, count_rows):
    before = count_rows(Link)
    r = client.post(
        "/links/", json={"movie_id": 1, "imdb_id": "1", "tmdb_id": "1"}
    )
    assert r.status_code == 409
    assert count_rows(Link) == before


def test_create_link_unknown_movie_returns_422(client, count_rows):
    before = count_rows(Link)
    r = client.post(
        "/links/", json={"movie_id": 999, "imdb_id": "1", "tmdb_id": "1"}
    )
    assert r.status_code == 422
    assert count_rows(Link) == before


def test_create_link_validation_errors(client):
    for imdb in ["abc", "12-34", "", "١٢٣"]:
        r = client.post(
            "/links/", json={"movie_id": 3, "imdb_id": imdb, "tmdb_id": "1"}
        )
        assert r.status_code == 422, imdb


def test_update_link_changes_db(client, fetch):
    r = client.put("/links/1", json={"imdb_id": "0114709", "tmdb_id": "00999"})

    assert r.status_code == 200, r.text
    assert r.json()["tmdb_id"] == "00999"
    assert r.json()["imdb_id"] == "0114709"

    row = fetch(Link, 1)
    assert row.tmdb_id == "00999"
    assert row.imdb_id == "0114709"


def test_update_link_put_requires_full_body(client, fetch):
    r = client.put("/links/1", json={"tmdb_id": "00999"})

    assert r.status_code == 422
    assert fetch(Link, 1).tmdb_id == "862"  # unchanged


def test_update_link_not_found(client):
    assert client.put("/links/999", json={"imdb_id": "1", "tmdb_id": "1"}).status_code == 404


def test_delete_link_removes_row(client, count_rows, fetch):
    before = count_rows(Link)

    r = client.delete("/links/1")

    assert r.status_code == 204
    assert count_rows(Link) == before - 1
    assert fetch(Link, 1) is None
    assert client.get("/links/1").status_code == 404


def test_delete_link_not_found(client):
    assert client.delete("/links/999").status_code == 404

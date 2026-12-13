import time

from models.tag import Tag

TS = 1_000_000_000


def test_list_tags_returns_all_fixtures(client):
    r = client.get("/tags/")
    assert r.status_code == 200
    body = r.json()
    assert len(body) == 3
    assert {t["tag"] for t in body} == {"pixar", "funny", "gritty"}


def test_list_tags_filters(client):
    by_movie = client.get("/tags/", params={"movie_id": 1}).json()
    assert {t["tag"] for t in by_movie} == {"pixar", "funny"}

    by_user = client.get("/tags/", params={"user_id": 1}).json()
    assert {t["tag"] for t in by_user} == {"pixar", "gritty"}

    assert client.get("/tags/", params={"movie_id": 999}).json() == []


def test_get_tag_returns_existing_item(client):
    r = client.get("/tags/1")
    assert r.status_code == 200
    body = r.json()
    assert body["id"] == 1
    assert body["tag"] == "pixar"
    assert (body["user_id"], body["movie_id"]) == (1, 1)
    assert body["timestamp"] == TS


def test_get_tag_not_found(client):
    assert client.get("/tags/999").status_code == 404


def test_create_tag_adds_row_and_strips_whitespace(client, count_rows, fetch):
    before = count_rows(Tag)
    t0 = int(time.time())

    r = client.post(
        "/tags/", json={"user_id": 3, "movie_id": 2, "tag": "  classic  "}
    )

    assert r.status_code == 201
    body = r.json()
    assert body["tag"] == "classic"
    assert body["timestamp"] >= t0
    assert count_rows(Tag) == before + 1
    assert fetch(Tag, body["id"]).tag == "classic"


def test_create_tag_unknown_movie_returns_422(client, count_rows):
    before = count_rows(Tag)
    r = client.post(
        "/tags/", json={"user_id": 1, "movie_id": 999, "tag": "x"}
    )
    assert r.status_code == 422
    assert count_rows(Tag) == before


def test_create_tag_validation_errors(client, count_rows):
    before = count_rows(Tag)
    bad = [
        {"user_id": 1, "movie_id": 1, "tag": ""},
        {"user_id": 1, "movie_id": 1, "tag": "   "},      # same spacje
        {"user_id": 1, "movie_id": 1, "tag": "x" * 256},  # za długi
        {"user_id": 0, "movie_id": 1, "tag": "x"},
    ]
    for payload in bad:
        assert client.post("/tags/", json=payload).status_code == 422, payload
    assert count_rows(Tag) == before


def test_update_tag_changes_db(client, fetch):
    r = client.patch("/tags/1", json={"tag": "animation"})

    assert r.status_code == 200
    assert r.json()["tag"] == "animation"
    assert r.json()["timestamp"] > TS

    row = fetch(Tag, 1)
    assert row.tag == "animation"
    assert (row.user_id, row.movie_id) == (1, 1)  # klucze nietknięte


def test_update_tag_not_found(client):
    assert client.patch("/tags/999", json={"tag": "x"}).status_code == 404


def test_delete_tag_removes_row(client, count_rows, fetch):
    before = count_rows(Tag)

    r = client.delete("/tags/1")

    assert r.status_code == 204
    assert count_rows(Tag) == before - 1
    assert fetch(Tag, 1) is None
    assert client.get("/tags/1").status_code == 404


def test_delete_tag_not_found(client):
    assert client.delete("/tags/999").status_code == 404

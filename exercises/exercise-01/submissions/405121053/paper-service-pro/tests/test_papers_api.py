from tests.conftest import PAPER, login


def create(client, headers, **overrides):
    r = client.post("/api/v1/papers", json={**PAPER, **overrides}, headers=headers)
    assert r.status_code == 201, r.text
    return r.json()


def test_create_requires_auth(client):
    assert client.post("/api/v1/papers", json=PAPER).status_code == 401


def test_create_normalises_and_keeps_author_order(client, auth):
    p = create(client, auth, authors=["Zed", "Amy", " zed "], tags=["ML", "ml", " Survey "])
    assert p["authors"] == ["Zed", "Amy"]          # order kept, duplicate removed
    assert p["tags"] == ["ml", "survey"]           # lower-cased, de-duplicated


def test_get_and_404(client, auth):
    pid = create(client, auth)["id"]
    assert client.get(f"/api/v1/papers/{pid}").json()["title"] == "Data Mining Survey"
    assert client.get("/api/v1/papers/999").status_code == 404


def test_validation_422(client, auth):
    r = client.post("/api/v1/papers", json={**PAPER, "year": 1500}, headers=auth)
    assert r.status_code == 422
    r = client.post("/api/v1/papers", json={**PAPER, "authors": []}, headers=auth)
    assert r.status_code == 422


def test_search_filter_sort_pagination(client, auth):
    create(client, auth, title="Alpha clustering", abstract="", year=2020, tags=["clustering"])
    create(client, auth, title="Beta transformers", abstract="", year=2022, tags=["nlp"])
    create(client, auth, title="Gamma clustering", abstract="", year=2024, tags=["clustering"])

    r = client.get("/api/v1/papers?q=clustering&sort_by=year&order=asc").json()
    assert [p["year"] for p in r["items"]] == [2020, 2024] and r["total"] == 2

    assert client.get("/api/v1/papers?tag=NLP").json()["total"] == 1
    assert client.get("/api/v1/papers?year=2022").json()["items"][0]["title"] == "Beta transformers"

    page = client.get("/api/v1/papers?limit=2&offset=2&sort_by=year&order=asc").json()
    assert page["total"] == 3 and len(page["items"]) == 1

    assert client.get("/api/v1/papers?limit=1000").status_code == 422
    assert client.get("/api/v1/papers?sort_by=password").status_code == 422


def test_update_partial(client, auth):
    pid = create(client, auth)["id"]
    r = client.patch(f"/api/v1/papers/{pid}", json={"year": 2025, "tags": ["new"]}, headers=auth)
    assert r.status_code == 200
    assert r.json()["year"] == 2025 and r.json()["tags"] == ["new"]
    assert r.json()["title"] == "Data Mining Survey"  # untouched
    # re-sending the same authors must not violate the (paper, author) primary key
    r = client.patch(f"/api/v1/papers/{pid}", json={"authors": ["Ali", "Sara"]}, headers=auth)
    assert r.status_code == 200 and r.json()["authors"] == ["Ali", "Sara"]


def test_only_owner_can_modify(client, auth):
    pid = create(client, auth)["id"]
    other = login(client, email="other@example.com")
    r = client.patch(f"/api/v1/papers/{pid}", json={"year": 2000}, headers=other)
    assert r.status_code == 403
    assert client.delete(f"/api/v1/papers/{pid}", headers=other).status_code == 403
    assert client.get(f"/api/v1/papers/{pid}").status_code == 200  # still there


def test_delete(client, auth):
    pid = create(client, auth)["id"]
    assert client.delete(f"/api/v1/papers/{pid}", headers=auth).status_code == 204
    assert client.get(f"/api/v1/papers/{pid}").status_code == 404


def test_stats(client, auth):
    create(client, auth, year=2020, tags=["a", "b"], authors=["X"])
    create(client, auth, year=2020, tags=["a"], authors=["X", "Y"])
    s = client.get("/api/v1/papers/stats").json()
    assert s["total"] == 2
    assert s["per_year"] == {"2020": 2}
    assert s["top_tags"][0] == {"tag": "a", "count": 2}
    assert s["top_authors"][0] == {"author": "X", "papers": 2}


def test_health_and_request_id(client):
    r = client.get("/health")
    assert r.status_code == 200 and "x-request-id" in r.headers

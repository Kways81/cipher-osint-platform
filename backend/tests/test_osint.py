from unittest.mock import MagicMock, patch

import pytest

from app.services.osint_engine import fetch_news, fetch_wikipedia


def test_fetch_news_returns_articles():
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {
        "articles": [
            {
                "title": "Spy arrested in London",
                "url": "https://example.com/spy",
                "description": "A spy was arrested.",
            },
            {
                "title": "No url article",
                "url": "",
                "description": "Should be filtered out.",
            },
        ]
    }

    with patch("app.services.osint_engine.httpx.get", return_value=mock_response):
        results = fetch_news("John Smith")

    assert len(results) == 1
    assert results[0]["title"] == "Spy arrested in London"
    assert results[0]["url"] == "https://example.com/spy"
    assert results[0]["summary"] == "A spy was arrested."
    assert results[0]["source"] == "newsapi"


def test_fetch_news_returns_empty_on_error():
    with patch("app.services.osint_engine.httpx.get", side_effect=Exception("network error")):
        results = fetch_news("John Smith")
    assert results == []


def test_fetch_wikipedia_returns_summary():
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {
        "title": "John Smith",
        "extract": "John Smith is a common name.",
        "content_urls": {
            "desktop": {"page": "https://en.wikipedia.org/wiki/John_Smith"}
        },
    }

    with patch("app.services.osint_engine.httpx.get", return_value=mock_response):
        result = fetch_wikipedia("John Smith")

    assert result is not None
    assert result["source"] == "wikipedia"
    assert result["title"] == "John Smith"
    assert result["url"] == "https://en.wikipedia.org/wiki/John_Smith"
    assert result["summary"] == "John Smith is a common name."


def test_fetch_wikipedia_returns_none_on_404():
    mock_response = MagicMock()
    mock_response.status_code = 404

    with patch("app.services.osint_engine.httpx.get", return_value=mock_response):
        result = fetch_wikipedia("NonexistentEntityXYZ")

    assert result is None


def test_fetch_wikipedia_returns_none_on_error():
    with patch("app.services.osint_engine.httpx.get", side_effect=Exception("timeout")):
        result = fetch_wikipedia("John Smith")
    assert result is None


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "osintanalyst", "email": "osint@cipher.gov", "password": "pass1234"
    })
    token = client.post("/api/v1/auth/login", json={
        "username": "osintanalyst", "password": "pass1234"
    }).json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def case_id(client, auth_headers):
    resp = client.post("/api/v1/cases", json={"title": "Op OSINT Test"}, headers=auth_headers)
    return resp.json()["data"]["id"]


@pytest.fixture
def entity_id(client, auth_headers, case_id):
    resp = client.post("/api/v1/entities", json={
        "case_id": case_id, "name": "John Smith", "type": "person"
    }, headers=auth_headers)
    return resp.json()["data"]["id"]


def test_search_osint_returns_results(client, auth_headers, entity_id):
    with patch("app.routers.osint.fetch_news") as mock_news, \
         patch("app.routers.osint.fetch_wikipedia") as mock_wiki:
        mock_news.return_value = [{
            "source": "newsapi",
            "title": "John Smith arrested",
            "url": "https://example.com/article1",
            "summary": "Former spy arrested in London.",
        }]
        mock_wiki.return_value = {
            "source": "wikipedia",
            "title": "John Smith",
            "url": "https://en.wikipedia.org/wiki/John_Smith",
            "summary": "John Smith is a common English name.",
        }
        resp = client.post("/api/v1/osint/search", json={
            "entity_id": entity_id,
            "entity_name": "John Smith",
        }, headers=auth_headers)

    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == 2
    sources = {r["source"] for r in data}
    assert sources == {"newsapi", "wikipedia"}


def test_search_osint_deduplicates_on_rerun(client, auth_headers, entity_id):
    news = [{
        "source": "newsapi",
        "title": "Duplicate article",
        "url": "https://example.com/dup",
        "summary": "Same article.",
    }]
    with patch("app.routers.osint.fetch_news", return_value=news), \
         patch("app.routers.osint.fetch_wikipedia", return_value=None):
        client.post("/api/v1/osint/search", json={"entity_id": entity_id, "entity_name": "John Smith"}, headers=auth_headers)
        resp = client.post("/api/v1/osint/search", json={"entity_id": entity_id, "entity_name": "John Smith"}, headers=auth_headers)

    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


def test_search_osint_entity_not_found(client, auth_headers):
    resp = client.post("/api/v1/osint/search", json={
        "entity_id": "00000000-0000-0000-0000-000000000000",
        "entity_name": "Ghost",
    }, headers=auth_headers)
    assert resp.status_code == 404


def test_search_osint_requires_auth(client, entity_id):
    resp = client.post("/api/v1/osint/search", json={
        "entity_id": entity_id, "entity_name": "John Smith"
    })
    assert resp.status_code == 401  # unauthenticated (was 403 pre-refresh)


def test_get_osint_results_for_case(client, auth_headers, case_id, entity_id):
    with patch("app.routers.osint.fetch_news") as mock_news, \
         patch("app.routers.osint.fetch_wikipedia") as mock_wiki:
        mock_news.return_value = [{
            "source": "newsapi",
            "title": "Agent spotted",
            "url": "https://example.com/agent",
            "summary": "Agent seen in Berlin.",
        }]
        mock_wiki.return_value = None
        client.post("/api/v1/osint/search", json={
            "entity_id": entity_id, "entity_name": "John Smith"
        }, headers=auth_headers)

    resp = client.get(f"/api/v1/osint/results?case_id={case_id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == 1
    assert data[0]["title"] == "Agent spotted"
    assert data[0]["source"] == "newsapi"


def test_get_osint_results_requires_case_id(client, auth_headers):
    resp = client.get("/api/v1/osint/results", headers=auth_headers)
    assert resp.status_code == 422


def test_get_osint_results_requires_auth(client, case_id):
    resp = client.get(f"/api/v1/osint/results?case_id={case_id}")
    assert resp.status_code == 401  # unauthenticated (was 403 pre-refresh)


def test_get_osint_results_nonexistent_case(client, auth_headers):
    resp = client.get(
        "/api/v1/osint/results?case_id=00000000-0000-0000-0000-000000000000",
        headers=auth_headers,
    )
    assert resp.status_code == 404  # isolation: unknown/unowned case

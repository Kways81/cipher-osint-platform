from urllib.parse import quote

import httpx

from app.config import settings


def fetch_news(entity_name: str) -> list[dict]:
    api_key = settings.NEWS_API_KEY
    try:
        response = httpx.get(
            "https://newsapi.org/v2/everything",
            params={"q": entity_name, "pageSize": 5},
            headers={"X-Api-Key": api_key},
            timeout=10.0,
        )
        response.raise_for_status()
        articles = response.json().get("articles", [])
        return [
            {
                "source": "newsapi",
                "title": a.get("title", ""),
                "url": a.get("url", ""),
                "summary": a.get("description"),
            }
            for a in articles
            if a.get("url")
        ]
    except Exception:  # noqa: BLE001 — degrade gracefully
        return []


def fetch_wikipedia(entity_name: str) -> dict | None:
    try:
        slug = quote(entity_name.replace(" ", "_"), safe="")
        response = httpx.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}",
            timeout=10.0,
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        data = response.json()
        return {
            "source": "wikipedia",
            "title": data.get("title", entity_name),
            "url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
            "summary": data.get("extract"),
        }
    except Exception:  # noqa: BLE001 — degrade gracefully
        return None

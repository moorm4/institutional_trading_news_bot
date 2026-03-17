"""Fetch current market-relevant news from NewsAPI with simple caching."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

from config import (
    CACHE_DIR,
    CACHE_TTL_MINUTES,
    DEFAULT_QUERY,
    MAX_ARTICLES,
    NEWS_API_KEY,
    NEWS_API_URL,
    TRUSTED_SOURCES,
)

LOGGER = logging.getLogger(__name__)


class NewsFetcher:
    """Fetches news articles from NewsAPI and optionally caches the raw payload."""

    def __init__(self, api_key: str | None = None, cache_ttl_minutes: int = CACHE_TTL_MINUTES):
        self.api_key = api_key or NEWS_API_KEY
        self.cache_ttl_minutes = cache_ttl_minutes

    def _cache_file(self) -> Path:
        today = datetime.now(timezone.utc).strftime("%Y%m%d")
        return CACHE_DIR / f"news_cache_{today}.json"

    def _is_cache_valid(self, cache_file: Path) -> bool:
        if not cache_file.exists():
            return False
        modified = datetime.fromtimestamp(cache_file.stat().st_mtime, tz=timezone.utc)
        age = datetime.now(timezone.utc) - modified
        return age <= timedelta(minutes=self.cache_ttl_minutes)

    def _load_cache(self, cache_file: Path) -> dict[str, Any]:
        LOGGER.info("Loading news from cache: %s", cache_file.name)
        return json.loads(cache_file.read_text(encoding="utf-8"))

    def _save_cache(self, cache_file: Path, payload: dict[str, Any]) -> None:
        cache_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def fetch_news(
        self,
        query: str = DEFAULT_QUERY,
        from_days_ago: int = 1,
        page_size: int = MAX_ARTICLES,
        use_cache: bool = True,
    ) -> list[dict[str, Any]]:
        """Fetch market news articles from trusted publishers.

        Raises:
            ValueError: If the API key is missing.
            RuntimeError: If the HTTP request or API response fails.
        """
        if not self.api_key:
            raise ValueError("Missing NEWSAPI_KEY environment variable.")

        cache_file = self._cache_file()
        if use_cache and self._is_cache_valid(cache_file):
            payload = self._load_cache(cache_file)
            return payload.get("articles", [])

        params = {
            "q": query,
            "sources": ",".join(TRUSTED_SOURCES),
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": min(page_size, 100),
            "from": (datetime.now(timezone.utc) - timedelta(days=from_days_ago)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        headers = {"X-Api-Key": self.api_key}

        LOGGER.info("Fetching fresh news from NewsAPI")
        try:
            response = requests.get(NEWS_API_URL, params=params, headers=headers, timeout=30)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise RuntimeError(f"Failed to fetch news: {exc}") from exc

        payload = response.json()
        if payload.get("status") != "ok":
            raise RuntimeError(f"NewsAPI error: {payload}")

        if use_cache:
            self._save_cache(cache_file, payload)

        return payload.get("articles", [])

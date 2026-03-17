"""Normalize, deduplicate, and prepare articles for downstream analysis."""

from __future__ import annotations

import hashlib
import logging
from datetime import datetime
from typing import Any

LOGGER = logging.getLogger(__name__)


class NewsParser:
    """Parses raw NewsAPI articles into a consistent internal structure."""

    @staticmethod
    def _stable_hash(text: str) -> str:
        return hashlib.sha256(text.strip().lower().encode("utf-8")).hexdigest()

    def parse_articles(self, raw_articles: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Normalize fields and remove duplicates by headline + content similarity proxy."""
        parsed: list[dict[str, Any]] = []
        seen_hashes: set[str] = set()

        for article in raw_articles:
            source = (article.get("source") or {}).get("name", "")
            title = (article.get("title") or "").strip()
            description = (article.get("description") or "").strip()
            content = (article.get("content") or "").strip()
            url = (article.get("url") or "").strip()
            published_at = (article.get("publishedAt") or "").strip()

            if not title:
                continue

            dedupe_key = self._stable_hash(f"{title}|{description}|{source}")
            if dedupe_key in seen_hashes:
                continue
            seen_hashes.add(dedupe_key)

            summary = description or content or title
            full_text = " ".join(part for part in [title, description, content] if part)

            parsed.append(
                {
                    "source": source,
                    "headline": title,
                    "summary": summary,
                    "content": content,
                    "full_text": full_text,
                    "published_at": self._normalize_date(published_at),
                    "url": url,
                }
            )

        LOGGER.info("Parsed %s unique articles", len(parsed))
        return parsed

    @staticmethod
    def _normalize_date(date_str: str) -> str:
        if not date_str:
            return ""
        try:
            return datetime.fromisoformat(date_str.replace("Z", "+00:00")).isoformat()
        except ValueError:
            return date_str

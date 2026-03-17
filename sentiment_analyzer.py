"""Institutional-style article analysis: sentiment, relevance, impact, narratives, assets."""

from __future__ import annotations

import logging
import math
import re
from collections import Counter
from typing import Any

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from config import ASSET_KEYWORDS, NARRATIVE_KEYWORDS

LOGGER = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Analyzes article sentiment, relevance, impact, narratives, and assets."""

    def __init__(self) -> None:
        self.vader = SentimentIntensityAnalyzer()

    def analyze_articles(self, articles: list[dict[str, Any]]) -> list[dict[str, Any]]:
        analyzed = []
        for article in articles:
            enriched = article.copy()
            text = article.get("full_text", "")

            sentiment_score = self._sentiment_score(text)
            sentiment_label = self._sentiment_label(sentiment_score)
            topic, narratives = self._detect_narratives(text)
            assets = self._extract_assets(text)
            relevance = self._relevance_score(text, assets, narratives)
            impact = self._impact_score(text, relevance, assets, narratives)
            confidence = self._confidence_score(text, assets, narratives)

            enriched.update(
                {
                    "topic": topic,
                    "narratives": narratives,
                    "affected_assets": assets,
                    "sentiment_label": sentiment_label,
                    "news_sentiment_score": sentiment_score,
                    "relevance_score": relevance,
                    "impact_score": impact,
                    "confidence_score": confidence,
                }
            )
            analyzed.append(enriched)

        LOGGER.info("Analyzed %s articles", len(analyzed))
        return analyzed

    def _sentiment_score(self, text: str) -> int:
        score = self.vader.polarity_scores(text).get("compound", 0.0)
        return int(round(score * 100))

    @staticmethod
    def _sentiment_label(score: int) -> str:
        if score <= -60:
            return "strong_negative"
        if score < -15:
            return "negative"
        if score <= 15:
            return "neutral"
        if score < 60:
            return "positive"
        return "strong_positive"

    def _detect_narratives(self, text: str) -> tuple[str, list[str]]:
        lower_text = text.lower()
        hits = Counter()
        for narrative, keywords in NARRATIVE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in lower_text:
                    hits[narrative] += 1

        if not hits:
            return "general_markets", []

        ordered = [name for name, _ in hits.most_common()]
        return ordered[0], ordered[:3]

    def _extract_assets(self, text: str) -> list[str]:
        lower_text = text.lower()
        found = []
        for asset, keywords in ASSET_KEYWORDS.items():
            if any(keyword in lower_text for keyword in keywords):
                found.append(asset)
        return sorted(set(found))

    def _relevance_score(self, text: str, assets: list[str], narratives: list[str]) -> int:
        lower_text = text.lower()
        macro_keywords = [
            "fed", "ecb", "inflation", "interest rate", "rates", "earnings", "recession",
            "oil", "yield", "treasury", "stocks", "market", "economy", "jobs",
        ]
        hits = sum(1 for keyword in macro_keywords if keyword in lower_text)
        score = 20 + hits * 8 + len(assets) * 10 + len(narratives) * 8
        return max(0, min(100, score))

    def _impact_score(
        self,
        text: str,
        relevance_score: int,
        assets: list[str],
        narratives: list[str],
    ) -> int:
        lower_text = text.lower()
        high_impact_terms = [
            "surge", "plunge", "slump", "shock", "unexpected", "record", "sanctions",
            "emergency", "default", "crisis", "cut rates", "hike rates", "war",
        ]
        impact_hits = sum(1 for term in high_impact_terms if term in lower_text)
        base = 0.45 * relevance_score + impact_hits * 10 + len(assets) * 6 + len(narratives) * 4
        return max(0, min(100, int(round(base))))

    def _confidence_score(self, text: str, assets: list[str], narratives: list[str]) -> int:
        word_count = max(1, len(re.findall(r"\w+", text)))
        richness = min(1.0, math.log(word_count + 1, 10) / 2)
        entity_bonus = min(0.3, len(assets) * 0.06 + len(narratives) * 0.05)
        confidence = int(round((0.55 + richness * 0.25 + entity_bonus) * 100))
        return max(0, min(100, confidence))

"""Aggregate article analyses into institutional-style market signals."""

from __future__ import annotations

import logging
from collections import Counter, defaultdict
from statistics import mean
from typing import Any

from config import WEIGHTS

LOGGER = logging.getLogger(__name__)


class ScoringEngine:
    """Computes aggregate market sentiment, regime, and asset-level biases."""

    def aggregate(
        self,
        articles: list[dict[str, Any]],
        historical_context: dict[str, Any],
    ) -> dict[str, Any]:
        if not articles:
            return self._empty_result(historical_context)

        overall_sentiment = int(round(mean(a["news_sentiment_score"] for a in articles)))
        overall_relevance = int(round(mean(a["relevance_score"] for a in articles)))
        overall_impact = int(round(mean(a["impact_score"] for a in articles)))
        overall_confidence = int(round(mean(a["confidence_score"] for a in articles)))

        final_score = self._final_score(
            current_sentiment=overall_sentiment,
            historical_sentiment=historical_context.get("historical_sentiment_score", 0),
            relevance=overall_relevance,
            impact=overall_impact,
            confidence=overall_confidence,
        )

        overall_market_sentiment = self._overall_sentiment_label(overall_sentiment)
        trading_bias = self._trading_bias(final_score)
        macro_regime = self._macro_regime(articles, final_score)
        narrative_summary = self._narrative_summary(articles)
        asset_biases = self._asset_biases(articles, historical_context)
        cluster_summary = self._cluster_summary(articles)

        result = {
            "overall_market_sentiment": overall_market_sentiment,
            "overall_news_sentiment_score": overall_sentiment,
            "overall_relevance_score": overall_relevance,
            "overall_impact_score": overall_impact,
            "average_confidence_score": overall_confidence,
            "final_trading_news_score": final_score,
            "trading_bias": trading_bias,
            "macro_regime": macro_regime,
            "dominant_narratives": narrative_summary,
            "asset_biases": asset_biases,
            "event_clusters": cluster_summary,
        }
        LOGGER.info("Aggregate final trading news score: %s", final_score)
        return result

    def _final_score(
        self,
        current_sentiment: int,
        historical_sentiment: int,
        relevance: int,
        impact: int,
        confidence: int,
    ) -> int:
        relevance_centered = (relevance - 50) * 2
        impact_centered = (impact - 50) * 2
        confidence_centered = (confidence - 50) * 2

        score = (
            current_sentiment * WEIGHTS["current_sentiment"]
            + historical_sentiment * WEIGHTS["historical_sentiment"]
            + relevance_centered * WEIGHTS["relevance"]
            + impact_centered * WEIGHTS["impact"]
            + confidence_centered * WEIGHTS["confidence_adjustment"]
        )
        return max(-100, min(100, int(round(score))))

    @staticmethod
    def _overall_sentiment_label(score: int) -> str:
        if score <= -35:
            return "risk_off"
        if score < -10:
            return "cautious"
        if score <= 10:
            return "balanced"
        if score < 35:
            return "constructive"
        return "risk_on"

    @staticmethod
    def _trading_bias(score: int) -> str:
        if score > 40:
            return "bullish_signal"
        if score < -40:
            return "bearish_signal"
        return "neutral"

    @staticmethod
    def _macro_regime(articles: list[dict[str, Any]], final_score: int) -> str:
        narratives = Counter(n for article in articles for n in article.get("narratives", []))
        top = narratives.most_common(2)
        top_names = {name for name, _ in top}

        if "inflation" in top_names or "monetary_policy" in top_names:
            return "macro_rates_driven"
        if "growth_recession" in top_names and final_score < 0:
            return "growth_scare"
        if "earnings" in top_names and final_score > 0:
            return "earnings_led_risk_on"
        if "geopolitics" in top_names:
            return "headline_risk_regime"
        if "technology_ai" in top_names and final_score > 0:
            return "ai_momentum"
        return "mixed_regime"

    @staticmethod
    def _narrative_summary(articles: list[dict[str, Any]]) -> list[dict[str, Any]]:
        counter = Counter(n for article in articles for n in article.get("narratives", []))
        total = sum(counter.values()) or 1
        return [
            {
                "narrative": narrative,
                "count": count,
                "share_pct": round(count / total * 100, 2),
            }
            for narrative, count in counter.most_common(5)
        ]

    def _asset_biases(
        self,
        articles: list[dict[str, Any]],
        historical_context: dict[str, Any],
    ) -> list[dict[str, Any]]:
        grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        hist = historical_context.get("historical_sentiment_score", 0)

        for article in articles:
            for asset in article.get("affected_assets", []):
                grouped[asset].append(article)

        output = []
        for asset, asset_articles in grouped.items():
            current_sent = mean(a["news_sentiment_score"] for a in asset_articles)
            relevance = mean(a["relevance_score"] for a in asset_articles)
            impact = mean(a["impact_score"] for a in asset_articles)
            confidence = mean(a["confidence_score"] for a in asset_articles)
            asset_score = self._final_score(
                current_sentiment=int(round(current_sent)),
                historical_sentiment=hist,
                relevance=int(round(relevance)),
                impact=int(round(impact)),
                confidence=int(round(confidence)),
            )
            output.append(
                {
                    "asset": asset,
                    "article_count": len(asset_articles),
                    "asset_news_score": asset_score,
                    "bias": self._trading_bias(asset_score),
                }
            )

        output.sort(key=lambda item: abs(item["asset_news_score"]), reverse=True)
        return output[:12]

    @staticmethod
    def _cluster_summary(articles: list[dict[str, Any]]) -> list[dict[str, Any]]:
        clusters: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for article in articles:
            clusters[article.get("cluster_id", -1)].append(article)

        summary = []
        for cluster_id, cluster_articles in clusters.items():
            representative = cluster_articles[0]
            summary.append(
                {
                    "cluster_id": cluster_id,
                    "article_count": len(cluster_articles),
                    "representative_headline": representative.get("headline", ""),
                    "avg_sentiment_score": int(round(mean(a["news_sentiment_score"] for a in cluster_articles))),
                    "top_assets": sorted(
                        {asset for article in cluster_articles for asset in article.get("affected_assets", [])}
                    )[:6],
                }
            )
        summary.sort(key=lambda item: item["article_count"], reverse=True)
        return summary

    def _empty_result(self, historical_context: dict[str, Any]) -> dict[str, Any]:
        return {
            "overall_market_sentiment": "balanced",
            "overall_news_sentiment_score": 0,
            "overall_relevance_score": 0,
            "overall_impact_score": 0,
            "average_confidence_score": 0,
            "final_trading_news_score": historical_context.get("historical_sentiment_score", 0),
            "trading_bias": "neutral",
            "macro_regime": "mixed_regime",
            "dominant_narratives": [],
            "asset_biases": [],
            "event_clusters": [],
        }

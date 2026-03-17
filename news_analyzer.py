"""End-to-end orchestration for the institutional trading news bot."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import HISTORY_FILE, OUTPUT_DIR
from historical_sentiment import HistoricalSentimentManager
from news_clusterer import NewsClusterer
from news_fetcher import NewsFetcher
from news_parser import NewsParser
from scoring_engine import ScoringEngine
from sentiment_analyzer import SentimentAnalyzer

LOGGER = logging.getLogger(__name__)


class NewsAnalysisPipeline:
    """Coordinates fetching, parsing, clustering, analysis, scoring, and persistence."""

    def __init__(self) -> None:
        self.fetcher = NewsFetcher()
        self.parser = NewsParser()
        self.clusterer = NewsClusterer()
        self.analyzer = SentimentAnalyzer()
        self.history_manager = HistoricalSentimentManager(HISTORY_FILE)
        self.scoring = ScoringEngine()

    def run(self) -> dict[str, Any]:
        raw_articles = self.fetcher.fetch_news()
        parsed_articles = self.parser.parse_articles(raw_articles)
        clustered_articles = self.clusterer.cluster_articles(parsed_articles)
        analyzed_articles = self.analyzer.analyze_articles(clustered_articles)

        history = self.history_manager.load_history()
        historical_context = self.history_manager.historical_context(history)
        aggregate_analysis = self.scoring.aggregate(analyzed_articles, historical_context)

        result = {
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "articles": [self._article_view(article) for article in analyzed_articles],
            "historical_context": historical_context,
            "aggregate_analysis": aggregate_analysis,
        }

        self.history_manager.update_history(aggregate_analysis)
        self._save_output(result)
        return result

    def _save_output(self, result: dict[str, Any]) -> Path:
        output_file = OUTPUT_DIR / f"news_analysis_{result['date']}.json"
        output_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        LOGGER.info("Saved analysis to %s", output_file)
        return output_file

    @staticmethod
    def _article_view(article: dict[str, Any]) -> dict[str, Any]:
        return {
            "source": article.get("source", ""),
            "headline": article.get("headline", ""),
            "summary": article.get("summary", ""),
            "topic": article.get("topic", ""),
            "narratives": article.get("narratives", []),
            "affected_assets": article.get("affected_assets", []),
            "cluster_id": article.get("cluster_id"),
            "published_at": article.get("published_at", ""),
            "sentiment_label": article.get("sentiment_label", "neutral"),
            "news_sentiment_score": article.get("news_sentiment_score", 0),
            "relevance_score": article.get("relevance_score", 0),
            "impact_score": article.get("impact_score", 0),
            "confidence_score": article.get("confidence_score", 0),
            "url": article.get("url", ""),
        }

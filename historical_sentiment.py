"""Historical sentiment storage and trend analysis."""

from __future__ import annotations

import json
import logging
import statistics
from datetime import datetime
from pathlib import Path
from typing import Any

LOGGER = logging.getLogger(__name__)


class HistoricalSentimentManager:
    """Reads and updates sentiment history in a local JSON file."""

    def __init__(self, history_file: Path):
        self.history_file = history_file

    def load_history(self) -> list[dict[str, Any]]:
        if not self.history_file.exists():
            return []
        try:
            return json.loads(self.history_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            LOGGER.warning("History file is corrupted. Starting with empty history.")
            return []

    def update_history(self, aggregate_result: dict[str, Any]) -> list[dict[str, Any]]:
        history = self.load_history()
        history.append(
            {
                "date": datetime.utcnow().strftime("%Y-%m-%d"),
                "overall_news_sentiment_score": aggregate_result.get("overall_news_sentiment_score", 0),
                "final_trading_news_score": aggregate_result.get("final_trading_news_score", 0),
            }
        )
        history = history[-60:]
        self.history_file.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
        return history

    def historical_context(self, history: list[dict[str, Any]]) -> dict[str, Any]:
        if not history:
            return {
                "historical_sentiment_score": 0,
                "historical_sentiment_trend": "stable",
            }

        sentiment_series = [item.get("overall_news_sentiment_score", 0) for item in history]
        score = int(round(sum(sentiment_series) / len(sentiment_series)))
        trend = self._trend_label(sentiment_series)
        return {
            "historical_sentiment_score": score,
            "historical_sentiment_trend": trend,
        }

    @staticmethod
    def _trend_label(values: list[int | float]) -> str:
        if len(values) < 4:
            return "stable"

        recent = values[-4:]
        delta = recent[-1] - recent[0]
        volatility = statistics.pstdev(recent)

        if volatility >= 18:
            return "volatile"
        if delta >= 10:
            return "improving"
        if delta <= -10:
            return "worsening"
        return "stable"

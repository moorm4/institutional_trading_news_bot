"""Application entry point for the institutional trading news bot."""

from __future__ import annotations

import json
import logging
import sys

from logger_setup import setup_logging
from news_analyzer import NewsAnalysisPipeline

LOGGER = logging.getLogger(__name__)


def main() -> int:
    setup_logging()
    try:
        pipeline = NewsAnalysisPipeline()
        result = pipeline.run()
        print(json.dumps(result["aggregate_analysis"], indent=2, ensure_ascii=False))
        return 0
    except Exception as exc:  # pylint: disable=broad-except
        LOGGER.exception("Application failed: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())

"""Configuration constants for the institutional trading news bot."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
CACHE_DIR = BASE_DIR / "cache"
HISTORY_FILE = BASE_DIR / "sentiment_history.json"

NEWS_API_KEY = os.getenv("NEWSAPI_KEY", "")
NEWS_API_URL = "https://newsapi.org/v2/everything"

TRUSTED_SOURCES = [
    "bbc-news",
    "reuters",
    "bloomberg",
    "financial-times",
    "cnbc",
    "the-wall-street-journal",
    "the-new-york-times",
]

DEFAULT_QUERY = (
    'markets OR stocks OR equities OR inflation OR "interest rates" OR fed OR ecb '
    'OR earnings OR oil OR gold OR usd OR eur OR recession OR treasury OR bitcoin'
)

MAX_ARTICLES = 100
CACHE_TTL_MINUTES = 60

# Scoring weights (must sum roughly to 1.0)
WEIGHTS = {
    "current_sentiment": 0.35,
    "historical_sentiment": 0.20,
    "relevance": 0.20,
    "impact": 0.20,
    "confidence_adjustment": 0.05,
}

# Keyword maps for narrative detection and asset extraction.
NARRATIVE_KEYWORDS = {
    "monetary_policy": [
        "fed", "federal reserve", "ecb", "interest rate", "rates", "hawkish",
        "dovish", "rate cut", "rate hike", "bond yields", "central bank",
    ],
    "inflation": [
        "inflation", "cpi", "ppi", "price pressures", "consumer prices",
        "sticky inflation", "deflation",
    ],
    "growth_recession": [
        "gdp", "recession", "growth", "slowdown", "hard landing", "soft landing",
        "pmi", "manufacturing", "services activity",
    ],
    "earnings": [
        "earnings", "guidance", "revenue", "profit", "margin", "quarterly results",
        "forecast", "beat estimates", "missed estimates",
    ],
    "energy_supply": [
        "oil", "opec", "gas", "natural gas", "supply disruption", "brent",
        "wti", "crude", "refinery",
    ],
    "geopolitics": [
        "war", "conflict", "sanctions", "tariffs", "trade war", "military",
        "election", "policy uncertainty", "china", "taiwan", "russia", "ukraine",
    ],
    "banking_credit": [
        "bank", "liquidity", "default", "credit", "downgrade", "debt",
        "treasury", "yield curve", "bond market",
    ],
    "technology_ai": [
        "ai", "artificial intelligence", "semiconductor", "chip", "nvidia",
        "cloud", "software", "cybersecurity",
    ],
    "crypto": [
        "bitcoin", "ethereum", "crypto", "etf", "token", "blockchain",
    ],
}

ASSET_KEYWORDS = {
    "AAPL": ["apple"],
    "TSLA": ["tesla"],
    "MSFT": ["microsoft"],
    "NVDA": ["nvidia"],
    "AMZN": ["amazon"],
    "GOOGL": ["alphabet", "google"],
    "META": ["meta", "facebook"],
    "S&P500": ["s&p 500", "sp500", "s&p"],
    "NASDAQ": ["nasdaq"],
    "DOW": ["dow jones", "dow"],
    "USD": ["usd", "dollar", "us dollar"],
    "EUR": ["eur", "euro"],
    "GBP": ["gbp", "pound sterling", "sterling"],
    "JPY": ["jpy", "yen"],
    "GOLD": ["gold", "bullion"],
    "SILVER": ["silver"],
    "OIL": ["oil", "brent", "wti", "crude"],
    "NATGAS": ["natural gas", "natgas"],
    "BTC": ["bitcoin", "btc"],
    "ETH": ["ethereum", "eth"],
    "BONDS": ["treasury", "bond yields", "yield curve", "sovereign debt"],
}

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

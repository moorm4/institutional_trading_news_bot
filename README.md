# Institutional Trading News Bot

Ein modularer Python-News-Analyzer für AI-gestützte Trading-Bots.

## Features

- Abruf von Markt-News über NewsAPI
- Fokus auf grosse internationale Quellen
- Sentiment-Analyse mit VADER
- Relevanz- und Impact-Scoring
- Asset-Erkennung
- Themen- und Narrative-Erkennung
- Clustering ähnlicher Meldungen
- Historisches Sentiment aus lokaler JSON-Datei
- Aggregate Market Bias + Asset Biases
- JSON-Output für Downstream-Trading-Logik

## Projektstruktur

```text
institutional_trading_news_bot/
├── main.py
├── config.py
├── logger_setup.py
├── news_fetcher.py
├── news_parser.py
├── news_clusterer.py
├── sentiment_analyzer.py
├── historical_sentiment.py
├── scoring_engine.py
├── news_analyzer.py
├── requirements.txt
├── sentiment_history.json   # wird automatisch erzeugt
├── output/                  # JSON-Ausgaben
└── cache/                   # API-Cache
```

## Installation

### 1. Virtuelle Umgebung

```bash
python -m venv .venv
```

### 2. Aktivieren

**Windows**
```bash
.venv\Scripts\activate
```

**Mac / Linux**
```bash
source .venv/bin/activate
```

### 3. Dependencies installieren

```bash
pip install -r requirements.txt
```

## NewsAPI Key setzen

Erstelle einen Account bei NewsAPI und setze dann die Umgebungsvariable.

**Windows CMD**
```bash
set NEWSAPI_KEY=DEIN_API_KEY
```

**Windows PowerShell**
```powershell
$env:NEWSAPI_KEY="DEIN_API_KEY"
```

**Mac / Linux**
```bash
export NEWSAPI_KEY="DEIN_API_KEY"
```

## Start

```bash
python main.py
```

## Ausgabe

Das Programm schreibt ein JSON in den Ordner `output/`, zum Beispiel:

```text
output/news_analysis_2026-03-10.json
```

Zusätzlich wird eine lokale Historie in `sentiment_history.json` geführt.

## Integration in einen Trading Bot

```python
import json

with open("output/news_analysis_2026-03-10.json", "r", encoding="utf-8") as f:
    data = json.load(f)

aggregate = data["aggregate_analysis"]
score = aggregate["final_trading_news_score"]
asset_biases = aggregate["asset_biases"]

print(score)
print(asset_biases[:3])
```

## Hinweise

- Das Clustering ist bewusst leichtgewichtig gehalten und basiert auf TF-IDF + Cosine Similarity.
- Relevanz, Impact und Macro-Regime basieren auf regelbasierten Heuristiken und können später leicht durch LLMs, NER oder FinBERT ersetzt werden.
- Das Modul ist als solide Basis gedacht, nicht als fertige institutionelle Alpha-Engine.

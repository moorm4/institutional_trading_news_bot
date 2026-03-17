"""Cluster similar articles into themes or events."""

from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

LOGGER = logging.getLogger(__name__)


class NewsClusterer:
    """Simple clustering by headline+summary similarity using TF-IDF."""

    def __init__(self, similarity_threshold: float = 0.28):
        self.similarity_threshold = similarity_threshold

    def cluster_articles(self, articles: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not articles:
            return []
        if len(articles) == 1:
            article = articles[0].copy()
            article["cluster_id"] = 0
            return [article]

        documents = [f"{a.get('headline', '')}. {a.get('summary', '')}" for a in articles]
        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform(documents)
        similarity = cosine_similarity(matrix)

        parent = list(range(len(articles)))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: int, b: int) -> None:
            pa, pb = find(a), find(b)
            if pa != pb:
                parent[pb] = pa

        for i in range(len(articles)):
            for j in range(i + 1, len(articles)):
                if similarity[i][j] >= self.similarity_threshold:
                    union(i, j)

        clusters = defaultdict(list)
        for idx in range(len(articles)):
            clusters[find(idx)].append(idx)

        cluster_id_map = {root: new_id for new_id, root in enumerate(clusters.keys())}
        clustered = []
        for idx, article in enumerate(articles):
            root = find(idx)
            enriched = article.copy()
            enriched["cluster_id"] = cluster_id_map[root]
            clustered.append(enriched)

        LOGGER.info("Clustered %s articles into %s groups", len(articles), len(cluster_id_map))
        return clustered

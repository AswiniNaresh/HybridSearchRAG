"""Semantic search functionality."""

import logging
from typing import List, Dict, Tuple
from src.vector_store import VectorStore
from src.config import SIMILARITY_THRESHOLD, TOP_K_RESULTS


logger = logging.getLogger(__name__)


class SemanticSearch:
    """Perform semantic search on documents."""

    def __init__(self, vector_store: VectorStore):
        """
        Initialize semantic search.

        Args:
            vector_store: VectorStore instance
        """
        self.vector_store = vector_store
        self.similarity_threshold = SIMILARITY_THRESHOLD
        self.top_k = TOP_K_RESULTS
        logger.info(
            f"SemanticSearch initialized with threshold: {self.similarity_threshold}, top_k: {self.top_k}"
        )

    def search(
        self, query: str, top_k: int = None, threshold: float = None
    ) -> List[Dict]:
        """
        Perform semantic search on the vector store.

        Args:
            query: Search query
            top_k: Override default top_k results
            threshold: Override default similarity threshold

        Returns:
            List of relevant documents with similarity scores
        """
        if not query:
            logger.warning("Empty query provided")
            return []

        top_k = top_k or self.top_k
        threshold = threshold if threshold is not None else self.similarity_threshold

        logger.info(f"Searching for: '{query}' (top_k={top_k}, threshold={threshold})")

        # Search vector store
        results = self.vector_store.search(query, top_k=top_k * 2)

        # Filter by threshold
        filtered_results = [
            result
            for result in results
            if result.get("similarity_score", 0) >= threshold
        ]

        # Return top_k results
        filtered_results = filtered_results[:top_k]

        logger.info(f"Found {len(filtered_results)} relevant results")
        return filtered_results

    def search_with_scores(self, query: str, top_k: int = None) -> List[Tuple[str, float]]:
        """
        Search and return results with similarity scores.

        Args:
            query: Search query
            top_k: Override default top_k results

        Returns:
            List of tuples (text, similarity_score)
        """
        results = self.search(query, top_k=top_k)
        return [
            (result["text"], result.get("similarity_score", 0)) for result in results
        ]

    def multi_search(self, queries: List[str], top_k: int = None) -> Dict[str, List[Dict]]:
        """
        Perform multiple searches.

        Args:
            queries: List of search queries
            top_k: Override default top_k results

        Returns:
            Dictionary with queries as keys and results as values
        """
        results = {}
        for query in queries:
            results[query] = self.search(query, top_k=top_k)
        return results

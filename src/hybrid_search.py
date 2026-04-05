"""
Hybrid search functionality: Semantic search (ChromaDB)
+ Keyword search (BM25)
"""

import logging
from typing import List, Dict
from rank_bm25 import BM25Okapi

from src.vector_store import VectorStore
from src.config import SIMILARITY_THRESHOLD, TOP_K_RESULTS

logger = logging.getLogger(__name__)


class HybridSearch:
    """
    Hybrid search combining:
    1) Semantic search (vector embeddings)
    2) Keyword search (BM25)
    """

    def __init__(self, vector_store: VectorStore, documents: List[str]):
        """
        Initialize Hybrid Search system

        Args:
            vector_store: ChromaDB vector store instance
            documents: List of raw document chunk texts
        """

        self.vector_store = vector_store
        self.documents = documents

        self.similarity_threshold = SIMILARITY_THRESHOLD
        self.top_k = TOP_K_RESULTS

        logger.info("Initializing BM25 keyword index...")

        # Tokenize documents for BM25
        tokenized_docs = [doc.split() for doc in documents]

        self.bm25 = BM25Okapi(tokenized_docs)

        logger.info("HybridSearch initialized successfully")

    def keyword_search(self, query: str, top_k: int):
        """
        Perform BM25 keyword search
        """

        tokenized_query = query.split()

        scores = self.bm25.get_scores(tokenized_query)

        ranked_results = sorted(
            list(zip(self.documents, scores)),
            key=lambda x: x[1],
            reverse=True
        )

        return ranked_results[:top_k]

    def semantic_search(self, query: str, top_k: int):
        """
        Perform semantic search via ChromaDB
        """

        return self.vector_store.search(query, top_k=top_k)

    def hybrid_search(self, query: str, top_k: int = None):
        """
        Combine semantic + keyword search results
        """

        if not query:
            logger.warning("Empty query provided")
            return []

        top_k = top_k or self.top_k

        logger.info(f"Running hybrid search for query: {query}")

        semantic_results = self.semantic_search(query, top_k * 2)
        keyword_results = self.keyword_search(query, top_k * 2)

        combined_scores = {}

        # Add semantic results
        for result in semantic_results:
            text = result["text"]
            score = result.get("similarity_score", 0)

            combined_scores[text] = combined_scores.get(text, 0) + score

        # Add keyword results
        for text, score in keyword_results:
            combined_scores[text] = combined_scores.get(text, 0) + score

        # Rank final results
        ranked_results = sorted(
            combined_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        final_results = [
            {"text": text, "combined_score": score}
            for text, score in ranked_results[:top_k]
        ]

        logger.info(f"Hybrid search returned {len(final_results)} results")

        return final_results
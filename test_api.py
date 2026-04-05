"""Test client for the Flask API."""

import requests
import json
import argparse
from typing import Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_URL = "http://localhost:5000/api/v1"


class APITestClient:
    """Test client for API endpoints."""

    def __init__(self, base_url: str = BASE_URL):
        """Initialize test client."""
        self.base_url = base_url

    def _make_request(
        self, method: str, endpoint: str, data: Dict[str, Any] = None, params: Dict = None
    ) -> Dict:
        """Make HTTP request."""
        url = f"{self.base_url}/{endpoint}"
        headers = {"Content-Type": "application/json"}

        try:
            if method == "GET":
                response = requests.get(url, params=params, headers=headers, timeout=30)
            elif method == "POST":
                response = requests.post(url, json=data, headers=headers, timeout=60)
            else:
                raise ValueError(f"Unsupported method: {method}")

            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {e}")
            return {"error": str(e)}

    def health_check(self) -> Dict:
        """Check API health."""
        print("\n=== Health Check ===")
        response = requests.get("http://localhost:5000/health")
        print(json.dumps(response.json(), indent=2))
        return response.json()

    def get_status(self) -> Dict:
        """Get system status."""
        print("\n=== System Status ===")
        result = self._make_request("GET", "status")
        print(json.dumps(result, indent=2))
        return result

    def ingest_documents(self) -> Dict:
        """Ingest documents."""
        print("\n=== Document Ingestion ===")
        result = self._make_request("POST", "ingest")
        print(json.dumps(result, indent=2))
        return result

    def semantic_search(self, query: str, top_k: int = 5) -> Dict:
        """Perform semantic search."""
        print(f"\n=== Semantic Search ===")
        print(f"Query: {query}")
        print(f"Top K: {top_k}")
        
        result = self._make_request("POST", "search", data={"query": query, "top_k": top_k})
        print(f"\nResults: {result.get('results_count', 0)} documents found")
        
        if result.get("results"):
            for i, res in enumerate(result["results"], 1):
                print(f"\n--- Result {i} ---")
                print(f"Similarity Score: {res.get('similarity_score', 0):.4f}")
                print(f"Text: {res.get('text', '')[:200]}...")

        return result

    def query_rag(self, question: str, top_k: int = 5) -> Dict:
        """Query with RAG (search + LLM)."""
        print(f"\n=== RAG Query ===")
        print(f"Question: {question}")
        print(f"Top K: {top_k}")
        
        result = self._make_request("POST", "query", data={"question": question, "top_k": top_k})
        
        print(f"\nAnswer:")
        print(result.get("answer", ""))
        
        print(f"\nSearch Results Used: {result.get('results_count', 0)}")
        
        return result

    def clear_database(self) -> Dict:
        """Clear the database."""
        print("\n=== Clear Database ===")
        result = self._make_request("POST", "clear")
        print(json.dumps(result, indent=2))
        return result

    def run_full_test(self) -> None:
        """Run full test suite."""
        print("Starting Full Test Suite...")

        try:
            # Health check
            self.health_check()

            # Get status
            self.get_status()

            # Ingest documents
            self.ingest_documents()

            # Get status again
            print("\n=== System Status After Ingestion ===")
            self.get_status()

            # Test semantic search
            test_queries = [
                "What is natural language processing?",
                "Explain transformer architecture",
                "What are foundation models?",
            ]

            for query in test_queries:
                self.semantic_search(query, top_k=3)

            # Test RAG queries
            test_questions = [
                "What are the main types of neural networks?",
                "How does attention mechanism work?",
                "What is the purpose of BERT?",
            ]

            for question in test_questions:
                self.query_rag(question, top_k=3)

            print("\n=== Full Test Completed Successfully ===")

        except Exception as e:
            logger.error(f"Test error: {e}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Test the RAG API")
    parser.add_argument(
        "--mode",
        choices=["full", "health", "status", "ingest", "search", "query", "clear"],
        default="full",
        help="Test mode to run",
    )
    parser.add_argument("--query", type=str, help="Query string for search or query mode")
    parser.add_argument("--top-k", type=int, default=5, help="Number of top results")

    args = parser.parse_args()
    client = APITestClient()

    if args.mode == "full":
        client.run_full_test()
    elif args.mode == "health":
        client.health_check()
    elif args.mode == "status":
        client.get_status()
    elif args.mode == "ingest":
        client.ingest_documents()
    elif args.mode == "search":
        if not args.query:
            print("Error: --query required for search mode")
            return
        client.semantic_search(args.query, args.top_k)
    elif args.mode == "query":
        if not args.query:
            print("Error: --query required for query mode")
            return
        client.query_rag(args.query, args.top_k)
    elif args.mode == "clear":
        client.clear_database()


if __name__ == "__main__":
    main()

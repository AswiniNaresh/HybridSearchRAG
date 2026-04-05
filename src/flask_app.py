"""Flask API for the Enhanced Search RAG system."""

import logging
import json
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify
from src.config import FLASK_HOST, FLASK_PORT, DEBUG_MODE
from src.document_processor import DocumentProcessor
from src.vector_store import VectorStore
from src.semantic_search import SemanticSearch
from src.hybrid_search import HybridSearch
from src.llm_handler import LLMHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

# Global components
doc_processor = None
vector_store = None
semantic_search = None
hybrid_search = None
llm_handler = None
initialized = False


def initialize_system():
    """Initialize all system components."""
    global doc_processor, vector_store, semantic_search, hybrid_search, llm_handler, initialized

    if initialized:
        logger.info("System already initialized")
        return

    try:
        logger.info("Initializing system components...")

        # Initialize components
        vector_store = VectorStore()
        semantic_search = SemanticSearch(vector_store)
        doc_processor = DocumentProcessor()
        chunks = doc_processor.process_document()
        documents = [chunk["text"] for chunk in chunks]
        hybrid_search = HybridSearch(vector_store, documents)
        llm_handler = LLMHandler()

        initialized = True
        logger.info("System initialization completed")

    except Exception as e:
        logger.error(f"Error initializing system: {e}")
        raise


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})


@app.route("/api/v1/status", methods=["GET"])
def get_status():
    """Get system status including vector store information."""
    if not initialized:
        return jsonify({"error": "System not initialized"}), 500

    try:
        vector_status = vector_store.get_status()
        return jsonify(
            {
                "system_status": "initialized",
                "components": {
                    "document_processor": "ready",
                    "vector_store": vector_status,
                    "semantic_search": "ready",
                    "llm_handler": "ready",
                },
                "timestamp": datetime.now().isoformat(),
            }
        )
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/ingest", methods=["POST"])
def ingest_documents():
    """Ingest and process documents."""
    if not initialized:
        return jsonify({"error": "System not initialized"}), 500

    try:
        logger.info("Starting document ingestion...")

        # Check if documents already exist
        status = vector_store.get_status()
        if status.get("document_count", 0) > 0:
            return jsonify(
                {
                    "message": "Documents already ingested",
                    "document_count": status.get("document_count"),
                }
            )

        # Process documents
        chunks = doc_processor.process_document()

        if not chunks:
            return jsonify({"error": "No chunks created from document"}), 400

        # Add to vector store
        vector_store.add_documents(chunks)

        return jsonify(
            {
                "message": "Documents ingested successfully",
                "chunks_created": len(chunks),
                "timestamp": datetime.now().isoformat(),
            }
        )

    except Exception as e:
        logger.error(f"Error ingesting documents: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/search", methods=["POST"])
def search():
    """Semantic search endpoint."""
    if not initialized:
        return jsonify({"error": "System not initialized"}), 500

    try:
        data = request.get_json()
        if not data or "query" not in data:
            return jsonify({"error": "Query parameter required"}), 400

        query = data.get("query")
        top_k = data.get("top_k", 500)

        logger.info(f"Searching for: {query}")

        # Perform semantic search
        #results = semantic_search.search(query, top_k=top_k)
        
        # Perform hybrid search
        results = hybrid_search.hybrid_search(query, top_k=top_k)

        return jsonify(
            {
                "query": query,
                "results_count": len(results),
                "results": results,
                "timestamp": datetime.now().isoformat(),
            }
        )

    except Exception as e:
        logger.error(f"Error during search: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/query", methods=["POST"])
def query_rag():
    """Query endpoint with semantic search and LLM response."""
    if not initialized:
        return jsonify({"error": "System not initialized"}), 500

    try:
        data = request.get_json()
        if not data or "question" not in data:
            return jsonify({"error": "Question parameter required"}), 400

        question = data.get("question")
        top_k = data.get("top_k", 3)

        logger.info(f"Processing question: {question}")

        # Semantic search
        #search_results = semantic_search.search(question, top_k=top_k)
        #Hybrid search
        search_results = hybrid_search.hybrid_search(question, top_k=top_k)

        if not search_results:
            return jsonify(
                {
                    "question": question,
                    "answer": "No relevant documents found.",
                    "search_results": [],
                    "timestamp": datetime.now().isoformat(),
                }
            )

        # Generate response using LLM
        response = llm_handler.generate_response(question, search_results, max_context=3)

        return jsonify(
            {
                "question": question,
                "answer": response,
                "search_results": search_results,
                "results_count": len(search_results),
                "timestamp": datetime.now().isoformat(),
            }
        )

    except Exception as e:
        logger.error(f"Error processing query: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/clear", methods=["POST"])
def clear_database():
    """Clear the vector database."""
    if not initialized:
        return jsonify({"error": "System not initialized"}), 500

    try:
        vector_store.clear_collection()
        logger.info("Vector store cleared")
        return jsonify(
            {
                "message": "Vector store cleared successfully",
                "timestamp": datetime.now().isoformat(),
            }
        )
    except Exception as e:
        logger.error(f"Error clearing database: {e}")
        return jsonify({"error": str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({"error": "Internal server error"}), 500


def run_server():
    """Run the Flask server."""
    try:
        logger.info(f"Starting Flask server on {FLASK_HOST}:{FLASK_PORT}")
        initialize_system()
        app.run(host=FLASK_HOST, port=FLASK_PORT, debug=DEBUG_MODE)
    except Exception as e:
        logger.error(f"Error running server: {e}")
        raise


if __name__ == "__main__":
    run_server()

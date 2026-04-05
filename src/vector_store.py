import logging
import os
from typing import List, Dict

import chromadb

from src.config import CHROMA_DB_PATH, COLLECTION_NAME

logger = logging.getLogger(__name__)


class VectorStore:
    """Manage ChromaDB vector store operations."""

    def __init__(self):
        """Initialize ChromaDB client and collection."""
        os.makedirs(CHROMA_DB_PATH, exist_ok=True)

        # ✅ NEW: Use PersistentClient (no deprecated config)
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

        self.collection = None
        self._initialize_collection()

        logger.info(f"VectorStore initialized with collection: {COLLECTION_NAME}")

    def _initialize_collection(self):
        """Initialize or get existing collection."""
        try:
            self.collection = self.client.get_collection(name=COLLECTION_NAME)
            logger.info(f"Loaded existing collection: {COLLECTION_NAME}")

        except Exception:
            logger.info(f"Creating new collection: {COLLECTION_NAME}")

            # ✅ Create collection (modern way)
            self.collection = self.client.create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )

    def add_documents(self, chunks: List[Dict[str, str]], batch_size: int = 100) -> None:
        logger.info(f"Adding {len(chunks)} chunks to vector store...")

        for i in range(0, len(chunks), batch_size):
            batch = chunks[i: i + batch_size]

            ids = [f"chunk_{chunk['chunk_id']}" for chunk in batch]
            texts = [chunk["text"] for chunk in batch]
            metadatas = [
                {"chunk_id": chunk["chunk_id"], "size": chunk.get("size", 0)}
                for chunk in batch
            ]

            try:
                self.collection.add(
                    ids=ids,
                    documents=texts,
                    metadatas=metadatas,
                )

                logger.info(f"Added batch {i // batch_size + 1}")

            except Exception as e:
                logger.error(f"Error adding documents: {e}")
                raise

        logger.info("All documents added successfully")

    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        if not self.collection:
            logger.error("Collection not initialized")
            return []

        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
            )

            formatted_results = []

            if results and results.get("documents"):
                docs = results["documents"][0]
                distances = results["distances"][0]
                metadatas = results["metadatas"][0]

                for doc, distance, metadata in zip(docs, distances, metadatas):
                    formatted_results.append({
                        "text": doc,
                        "similarity_score": 1 - distance,
                        "metadata": metadata,
                    })

            return formatted_results

        except Exception as e:
            logger.error(f"Search error: {e}")
            return []

    def get_status(self) -> Dict:
        try:
            return {
                "status": "healthy",
                "collection_name": COLLECTION_NAME,
                "document_count": self.collection.count(),
                "db_path": CHROMA_DB_PATH,
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def clear_collection(self) -> None:
        try:
            self.client.delete_collection(name=COLLECTION_NAME)
            self._initialize_collection()
            logger.info("Collection reset successful")

        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
            raise
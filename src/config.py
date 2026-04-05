"""Configuration settings for the RAG application."""

import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
DEBUG_MODE = os.getenv("DEBUG_MODE", "False").lower() == "true"

# LLM Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", 0.7))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", 1024))

# ChromaDB Configuration
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./db/chromadb")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "documents")

# Data Configuration
DATA_FOLDER = os.getenv("DATA_FOLDER", "./data")
PDF_FILE = os.getenv("PDF_FILE", "foundation-models-for-natural-language-processing-gerhard-paa-and-sven-giesselbach-839.pdf")

# NLTK Configuration
NLTK_STOP_WORDS_LANG = os.getenv("NLTK_STOP_WORDS_LANG", "english")
MIN_CHUNK_SIZE = int(os.getenv("MIN_CHUNK_SIZE", 500))
MAX_CHUNK_SIZE = int(os.getenv("MAX_CHUNK_SIZE", 1200))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 100))

# Semantic Search Configuration
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", 0.85))
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", 3))

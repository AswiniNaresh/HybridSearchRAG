# Enhanced Search RAG System

A comprehensive Retrieval-Augmented Generation (RAG) system with Semantic Search, ChromaDB Vector Store, and Groq LLM integration using Flask API.

## Features

- **PDF Document Processing**: Extracts and processes PDF documents with intelligent chunking
- **NLTK Preprocessing**: Advanced text preprocessing including:
  - Tokenization
  - Stop word removal
  - Lemmatization
  - Statistical analysis
- **ChromaDB Vector Store**: Persistent vector database with semantic similarity search
- **Semantic Search**: Finds contextually relevant documents based on queries
- **Groq LLM Integration**: Uses Groq's fast LLM for response generation
- **Flask REST API**: Easy-to-use endpoints for document ingestion, search, and querying
- **Langchain Integration**: Leverages langchain_community for LLM operations

## Project Structure

```
BETTERSEARCHRAG/
├── src/
│   ├── __init__.py                 # Package initialization
│   ├── config.py                   # Configuration settings
│   ├── document_processor.py        # PDF processing & NLTK preprocessing
│   ├── vector_store.py             # ChromaDB operations
│   ├── semantic_search.py          # Semantic search functionality
│   ├── llm_handler.py              # Groq LLM handler
│   └── flask_app.py                # Flask API server
├── data/
│   └── foundation-models-for-natural-language-processing-gerhard-paa-and-sven-giesselbach-839.pdf
├── db/
│   └── chromadb/                   # ChromaDB persistent storage
├── main.py                         # Server entry point
├── test_api.py                     # API testing client
├── requirements.txt                # Python dependencies
├── .env                            # Environment configuration
└── README.md                       # This file
```

## Installation

### Prerequisites
- Python 3.8 or higher
- Groq API key (get from [Groq Console](https://console.groq.com))

### Setup Steps

1. **Clone/Navigate to the project directory**
   ```bash
   cd BETTERSEARCHRAG
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # On Windows
   # OR
   source venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   - Copy or update `.env` file
   - Set your `GROQ_API_KEY`
   - Adjust other settings as needed

5. **Verify PDF file**
   - Ensure the PDF file exists at: `data/foundation-models-for-natural-language-processing-gerhard-paa-and-sven-giesselbach-839.pdf`

## Usage

### Starting the Server

```bash
python main.py
```

The API will be available at `http://localhost:5000`

### API Endpoints

#### 1. Health Check
```bash
GET /health
```
Returns system health status.

#### 2. System Status
```bash
GET /api/v1/status
```
Returns detailed system status including vector store information.

#### 3. Ingest Documents
```bash
POST /api/v1/ingest
```
Processes and ingests the PDF document into the vector store.

**Response:**
```json
{
  "message": "Documents ingested successfully",
  "chunks_created": 45,
  "timestamp": "2026-04-05T12:34:56.789123"
}
```

#### 4. Semantic Search
```bash
POST /api/v1/search
```
Performs semantic search to find relevant documents.

**Request Body:**
```json
{
  "query": "What is natural language processing?",
  "top_k": 5
}
```

**Response:**
```json
{
  "query": "What is natural language processing?",
  "results_count": 3,
  "results": [
    {
      "text": "Natural language processing is...",
      "similarity_score": 0.95,
      "metadata": {"chunk_id": 12}
    }
  ]
}
```

#### 5. Query with RAG
```bash
POST /api/v1/query
```
Performs semantic search and generates an LLM response.

**Request Body:**
```json
{
  "question": "Explain how transformers work",
  "top_k": 5
}
```

**Response:**
```json
{
  "question": "Explain how transformers work",
  "answer": "Transformers are neural network architectures that...",
  "search_results": [...],
  "results_count": 3,
  "timestamp": "2026-04-05T12:34:56.789123"
}
```

#### 6. Clear Database
```bash
POST /api/v1/clear
```
Clears all documents from the vector store.

## Testing

### Using the Test Client

1. **Start the server** in one terminal:
   ```bash
   python main.py
   ```

2. **In another terminal, run tests:**
   ```bash
   # Run full test suite
   python test_api.py --mode full

   # Run specific mode
   python test_api.py --mode search --query "What is BERT?" --top-k 3
   python test_api.py --mode query --query "How does attention work?" --top-k 3
   python test_api.py --mode ingest
   python test_api.py --mode status
   ```

### Using cURL

```bash
# Health check
curl http://localhost:5000/health

# Get status
curl http://localhost:5000/api/v1/status

# Ingest documents
curl -X POST http://localhost:5000/api/v1/ingest

# Search
curl -X POST http://localhost:5000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{"query": "What is NLP?", "top_k": 5}'

# Query with RAG
curl -X POST http://localhost:5000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Explain transformers", "top_k": 5}'
```

## Configuration

Edit `.env` file to customize:

```python
# API Settings
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
DEBUG_MODE=False

# Groq LLM Settings
GROQ_API_KEY=your_key_here
LLM_MODEL=llama-3.1-8b-instant
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=1024

# Vector Store Settings
CHROMA_DB_PATH=./db/chromadb
COLLECTION_NAME=documents

# Document Processing
MIN_CHUNK_SIZE=300
MAX_CHUNK_SIZE=1000
CHUNK_OVERLAP=100
NLTK_STOP_WORDS_LANG=english

# Search Settings
SIMILARITY_THRESHOLD=0.5
TOP_K_RESULTS=3
```

## Key Components

### Document Processor (`document_processor.py`)
- Extracts text from PDF files
- Applies NLTK preprocessing:
  - **Tokenization**: Splits text into words and sentences
  - **Normalization**: Converts to lowercase, removes special characters
  - **Stop Word Removal**: Filters common words
  - **Lemmatization**: Reduces words to root form
- Implements intelligent chunking with overlap

### Vector Store (`vector_store.py`)
- Uses ChromaDB for persistent vector storage
- Provides semantic similarity search
- Manages document ingestion and retrieval
- Automatic embedding generation

### Semantic Search (`semantic_search.py`)
- Wraps vector store functionality
- Configurable similarity thresholds
- Returns ranked results by relevance
- Supports batch queries

### LLM Handler (`llm_handler.py`)
- Integrates Groq API
- Uses langchain_community for LLM operations
- Generates context-aware responses
- Manages prompt templates

### Flask API (`flask_app.py`)
- RESTful API endpoints
- Error handling and logging
- JSON request/response format
- Comprehensive logging

## Performance Tips

1. **Chunk Size**: Adjust `MIN_CHUNK_SIZE` and `MAX_CHUNK_SIZE` for better context
2. **Similarity Threshold**: Lower threshold for broader results, higher for stricter matching
3. **Top K Results**: Increase for more context, decrease for faster responses
4. **LLM Model**: Use faster models for better performance (default: mixtral-8x7b)

## Troubleshooting

### NLTK Resource Error
If you see "Resource not found" errors, NLTK resources will be downloaded automatically on first run.

### ChromaDB Lock Error
If you see database lock errors:
1. Ensure no other instances are running
2. Check file permissions on `db/chromadb` directory
3. Restart the server

### Groq API Errors
- Verify your API key is correct in `.env`
- Check your Groq account for rate limits
- Ensure you have appropriate model access

### Memory Issues
If processing large PDFs:
1. Reduce `MAX_CHUNK_SIZE`
2. Increase `CHUNK_OVERLAP` for better context
3. Use `TOP_K_RESULTS=1` for faster searches

## Dependencies

Key libraries used:
- **Flask**: Web framework for REST API
- **ChromaDB**: Vector database
- **Langchain**: LLM orchestration
- **Langchain-Groq**: Groq LLM integration
- **Groq**: Fast LLM API
- **NLTK**: Natural Language Processing toolkit
- **PyPDF**: PDF text extraction
- **Pydantic**: Data validation

See `requirements.txt` for complete list and versions.

## License

This project is provided as-is for educational and research purposes.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review API logs for error messages
3. Verify configuration in `.env`
4. Test endpoints individually using `test_api.py`

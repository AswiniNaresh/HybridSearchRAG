# Quick Start Guide

## 1. Prerequisites Check

Make sure you have:
- Python 3.8+ installed
- Groq API key (obtained from https://console.groq.com)
- PDF file at: `data/foundation-models-for-natural-language-processing-gerhard-paa-and-sven-giesselbach-839.pdf`

## 2. Setup (First Time Only)

```bash
# Navigate to project directory
cd BETTERSEARCHRAG

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 3. Configure

Edit `.env` file and ensure:
```
GROQ_API_KEY=your_actual_groq_api_key_here
FLASK_PORT=5000
```

## 4. Run the Server

```bash
python main.py
```

You should see:
```
Starting Enhanced Search RAG API Server...
INFO:root:Starting Flask server on 0.0.0.0:5000
```

## 5. Test in Another Terminal

```bash
# Full test suite
python test_api.py --mode full

# Or test specific endpoints:

# Check if server is running
curl http://localhost:5000/health

# Check system status
curl http://localhost:5000/api/v1/status

# Ingest documents
curl -X POST http://localhost:5000/api/v1/ingest

# Search
curl -X POST http://localhost:5000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{"query": "What is natural language processing?", "top_k": 3}'

# Query with RAG
curl -X POST http://localhost:5000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Explain the transformer architecture", "top_k": 3}'
```

## 6. Using the Test Client

```bash
# Full test suite (ingests documents and runs all tests)
python test_api.py --mode full

# Just test ingestion
python test_api.py --mode ingest

# Search for something specific
python test_api.py --mode search --query "neural networks" --top-k 3

# Query with LLM response
python test_api.py --mode query --query "What is deep learning?" --top-k 3

# Check system status
python test_api.py --mode status

# Clear database
python test_api.py --mode clear
```

## 7. Configuration

Edit `.env` to customize:

```bash
# API Settings
FLASK_PORT=5000

# LLM Settings
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=1024

# Search Settings
TOP_K_RESULTS=3
SIMILARITY_THRESHOLD=0.5

# Chunk Settings
MIN_CHUNK_SIZE=300
MAX_CHUNK_SIZE=1000
```

## 8. Project Structure

```
BETTERSEARCHRAG/
├── src/
│   ├── config.py              # Settings
│   ├── document_processor.py   # PDF + NLTK preprocessing
│   ├── vector_store.py         # ChromaDB operations
│   ├── semantic_search.py      # Search functionality
│   ├── llm_handler.py          # Groq integration
│   └── flask_app.py            # API endpoints
├── data/                       # Your PDF files
├── db/                         # Vector database (auto-created)
├── main.py                     # Start server here
├── test_api.py                 # Test endpoints
├── requirements.txt            # Dependencies
├── .env                        # Configuration
└── README.md                   # Full documentation
```

## 9. Common Issues & Solutions

### Issue: "GROQ_API_KEY not set"
**Solution:** Update `.env` with your actual Groq API key

### Issue: "PDF file not found"
**Solution:** Ensure PDF exists at correct path in `data/` folder

### Issue: "Port 5000 already in use"
**Solution:** Change FLASK_PORT in `.env` to 5001 or higher

### Issue: NLTK resources error
**Solution:** Run in Python REPL:
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('wordnet')
```

## 10. API Endpoint Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Check if server is running |
| `/api/v1/status` | GET | Get system status |
| `/api/v1/ingest` | POST | Load PDF and create vector DB |
| `/api/v1/search` | POST | Semantic search query |
| `/api/v1/query` | POST | Full RAG (search + LLM) |
| `/api/v1/clear` | POST | Reset vector database |

## 11. Example Usage

### Step 1: Start Server
```bash
python main.py
```

### Step 2: Ingest Documents (first time only)
```bash
python test_api.py --mode ingest
```

### Step 3: Ask Questions (multiple times)
```bash
python test_api.py --mode query --query "What are transformers?" --top-k 3
```

## 12. Performance Tips

- First ingestion takes ~2-5 minutes (processes PDF + creates embeddings)
- Subsequent queries are fast (~1-3 seconds)
- Adjust TOP_K_RESULTS for speed vs accuracy
- Increase LLM_MAX_TOKENS if answers are cut off

## 13. Monitoring

Check logs in terminal while server is running for:
- Document processing progress
- Search performance metrics
- LLM response generation
- Any errors or warnings

## Success Indicators

✅ Server starts without errors
✅ Health check returns status: "healthy"
✅ Ingest completes with chunk count
✅ Search returns relevant documents
✅ Query returns LLM-generated answers

## Next Steps

1. ✅ Complete Quick Start
2. Read full [README.md](README.md) for detailed documentation
3. Check [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) for architecture details
4. Customize configuration in `.env`
5. Integrate API into your application

## Getting Help

- Check terminal logs for error messages
- Review API responses in test_api.py output
- Verify configuration in `.env`
- Test endpoints individually
- Check README.md troubleshooting section

---

**Ready to go!** Start with `python main.py` and enjoy your new RAG system! 🚀

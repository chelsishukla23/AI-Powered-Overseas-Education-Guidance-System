# Chatbot Setup & Deployment Guide

## 📋 Prerequisites

### System Requirements
- Python 3.8 or higher
- Node.js 16+ (for frontend)
- 4GB RAM minimum (8GB recommended)
- 2GB free disk space

### Required Packages
```bash
# Python packages (already in requirements.txt)
pip install fastapi uvicorn openai sentence-transformers faiss-cpu numpy pydantic python-dotenv

# Optional for development
pip install pytest pytest-asyncio httpx
```

## 🚀 Step-by-Step Setup

### Step 1: Environment Configuration

1. **Copy environment template:**
```bash
cp .env.example .env
```

2. **Configure OpenAI API (Optional but Recommended):**
- Get API key from: https://platform.openai.com/api-keys
- Add to `.env`: `OPENAI_API_KEY=sk-...`
- Cost: ~$0.002 per query (GPT-4o-mini)

3. **Local-only mode (No API key needed):**
- Leave `OPENAI_API_KEY` blank
- Chatbot will use sentence-transformers for embeddings
- Responses will be template-based (simpler but functional)

### Step 2: Build Knowledge Base

**Option A: With OpenAI (Recommended)**
```bash
python backend/chatbot/knowledge_builder.py --build
```

**Option B: Local-only Mode**
```bash
python backend/chatbot/knowledge_builder.py --build --force-local
```

**What it does:**
- Loads data from `data/programs.csv`, `WebScraped_data/csv/Processed_data.csv`, `docs/faq.csv`
- Generates embeddings for all documents
- Creates FAISS vector index in `backend/chatbot/index/`
- Takes 2-5 minutes depending on data size

**Output:**
```
✅ KNOWLEDGE BASE BUILD COMPLETE!
📊 Total vectors: 245
📏 Dimension: 384 (local) or 1536 (OpenAI)
📁 Index location: backend/chatbot/index/
```

### Step 3: Start Backend Server

```bash
# From project root
uvicorn backend.main:app --reload --port 8000

# Or with custom host/port
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

**Verify it's running:**
- Open: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/chat/health

### Step 4: Test the Chatbot API

**Using curl:**
```bash
# 1. Create session
curl -X POST http://localhost:8000/chat/start \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test_user"}'

# Response: {"session_id": "abc-123-def-456", "message": "..."}

# 2. Send message (replace SESSION_ID)
curl -X POST http://localhost:8000/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "SESSION_ID",
    "message": "What GRE score do I need for MIT?"
  }'
```

**Using Python:**
```python
import requests

# Start session
response = requests.post('http://localhost:8000/chat/start', json={})
session_id = response.json()['session_id']

# Send message
response = requests.post('http://localhost:8000/chat/message', json={
    'session_id': session_id,
    'message': 'Tell me about Stanford CS program'
})

print(response.json())
```

### Step 5: Run Frontend (Optional)

1. **Install dependencies:**
```bash
cd frontend
npm install axios
```

2. **Configure API URL:**
Create `frontend/.env`:
```
VITE_API_URL=http://localhost:8000
```

3. **Add route to your app:**
```javascript
// In your React router setup
import ChatPage from './pages/ChatPage';

<Route path="/chat" element={<ChatPage />} />
```

4. **Start dev server:**
```bash
npm run dev
```

5. **Access chatbot:**
- Open: http://localhost:3000/chat (or your frontend port)

## 🧪 Testing

### Run Unit Tests
```bash
# All tests
pytest backend/chatbot/tests/ -v

# Specific test
pytest backend/chatbot/tests/test_rag.py -v

# With coverage
pytest backend/chatbot/tests/ --cov=backend/chatbot
```

### Test Endpoints
```bash
# Health check
curl http://localhost:8000/chat/health

# Get API info
curl http://localhost:8000/chat/
```

## 🔧 Troubleshooting

### Issue: "FAISS index not found"
**Solution:**
```bash
python backend/chatbot/knowledge_builder.py --build
```

### Issue: "OpenAI API key not set" warnings
**Solution:**
- Either add `OPENAI_API_KEY` to `.env`
- Or ignore (chatbot will use local fallback)

### Issue: "ModuleNotFoundError: No module named 'openai'"
**Solution:**
```bash
pip install -r backend/requirements.txt
```

### Issue: "Session not found"
**Solution:**
- Sessions expire after 1 hour (SESSION_TTL)
- Create new session or increase TTL in `.env`

### Issue: "No relevant passages found"
**Solution:**
- Check if knowledge base was built correctly
- Verify data files exist in `data/` and `WebScraped_data/csv/`
- Rebuild index: `python backend/chatbot/knowledge_builder.py --rebuild`

### Issue: Slow responses
**Possible causes:**
- First query loads models (wait 10-30 seconds)
- Large knowledge base (optimize by filtering data)
- OpenAI API latency (switch to local mode)

## 📊 Performance Optimization

### For Production:

1. **Use OpenAI for embeddings:**
- Faster than local models
- Better quality
- Cost: ~$0.0001 per 1000 tokens

2. **Cache embeddings:**
- Already implemented in `embeddings.py`
- LRU cache with 100 items

3. **Use Redis for sessions:**
```python
# In sessions.py, replace file-based storage with Redis
import redis
r = redis.Redis(host='localhost', port=6379)
```

4. **Deploy with Gunicorn:**
```bash
gunicorn backend.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

5. **Enable response caching:**
- Already implemented in `agent.py`
- Adjust `_cache_max_size` for your needs

## 🔐 Security Best Practices

1. **API Key Security:**
```bash
# Never commit .env file
echo ".env" >> .gitignore

# Use environment variables in production
export OPENAI_API_KEY=sk-...
```

2. **Rate Limiting:**
- Already implemented (50 requests per session)
- Adjust in `routes/chat.py`: `MAX_REQUESTS_PER_SESSION`

3. **Input Sanitization:**
- Already implemented in `llm_client.py`: `sanitize_input()`
- Removes prompt injection patterns

4. **CORS Configuration:**
```python
# In backend/main.py, restrict origins in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific domain
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

## 📈 Monitoring & Logging

### Enable detailed logging:
```python
# In .env
LOG_LEVEL=DEBUG
```

### View logs:
```bash
# Real-time logs
tail -f logs/chatbot.log

# Filter errors
grep "ERROR" logs/chatbot.log
```

### Monitor health:
```bash
# Periodic health check
watch -n 10 curl -s http://localhost:8000/chat/health | jq
```

## 🚢 Deployment

### Docker Deployment (Recommended)

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Build knowledge base
RUN python backend/chatbot/knowledge_builder.py --build

EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t university-chatbot .
docker run -p 8000:8000 --env-file .env university-chatbot
```

### Cloud Deployment Options

**Heroku:**
```bash
# Procfile
web: uvicorn backend.main:app --host 0.0.0.0 --port $PORT
```

**AWS EC2:**
```bash
# Install dependencies
sudo apt update
sudo apt install python3-pip
pip3 install -r backend/requirements.txt

# Run with systemd
sudo systemctl start university-chatbot
```

**Google Cloud Run:**
```bash
gcloud run deploy university-chatbot \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [OpenAI API Docs](https://platform.openai.com/docs)
- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [Sentence Transformers](https://www.sbert.net/)

## 💡 Tips

1. **Start with local mode** to test without API costs
2. **Build index once**, reuse for multiple sessions
3. **Monitor OpenAI costs** at https://platform.openai.com/usage
4. **Rebuild index** when adding new data
5. **Test with diverse queries** to verify quality

## ❓ FAQ

**Q: Do I need an OpenAI API key?**
A: No, but recommended for better responses. Local mode works without it.

**Q: How much does it cost?**
A: ~$0.002 per query with GPT-4o-mini. Local mode is free.

**Q: Can I use my own data?**
A: Yes! Add CSV files to `data/` and modify `knowledge_builder.py`.

**Q: How do I update the knowledge base?**
A: Rebuild index: `python backend/chatbot/knowledge_builder.py --rebuild`

**Q: Can I deploy without Docker?**
A: Yes, use uvicorn or gunicorn directly.

---

**Need help?** Check `/docs` endpoint or create an issue on GitHub.

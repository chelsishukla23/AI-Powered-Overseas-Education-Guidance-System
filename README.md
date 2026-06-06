# University Recommendation System with AI-Powered Chatbot

A comprehensive web application that helps students find suitable universities for undergraduate and graduate programs, enhanced with an intelligent chatbot for personalized guidance.

## 🎓 Features

### 1. University Recommendation Engine
- **Graduate Program Recommendations**: K-NN algorithm based on GRE scores and GPA
- **Undergraduate Program Recommendations**: Filtering based on SAT scores and tuition budget
- **Data-driven insights**: Recommendations based on real admission statistics

### 2. AI-Powered Chatbot (NEW!)
- **Conversational Q&A**: Natural language interface for university guidance
- **RAG (Retrieval-Augmented Generation)**: Grounded responses using knowledge base
- **Multi-source Knowledge Base**: 
  - Graduate admissions data
  - Program catalogs (30+ universities)
  - Comprehensive FAQ (15+ common questions)
- **Smart Features**:
  - Context-aware conversations with session management
  - Source citations for transparency
  - Confidence scoring (High/Medium/Low)
  - Follow-up question suggestions
  - Support for user profiles (GPA, GRE, preferences)

### 3. Dual LLM Support
- **Primary**: OpenAI Chat Completions API (GPT-4o-mini/GPT-4)
- **Fallback**: Local template-based generation (works offline)
- **Flexible Embeddings**: OpenAI embeddings or sentence-transformers

## 🏗️ Architecture

```
University_Recommendation_System/
├── backend/
│   ├── chatbot/                    # AI Chatbot Module
│   │   ├── __init__.py
│   │   ├── knowledge_builder.py    # Build knowledge base & FAISS index
│   │   ├── embeddings.py           # Text embedding utilities
│   │   ├── rag.py                  # Retrieval logic
│   │   ├── llm_client.py           # LLM interface (OpenAI + fallback)
│   │   ├── agent.py                # Core orchestration
│   │   ├── sessions.py             # Session management
│   │   ├── index/                  # FAISS index & metadata
│   │   ├── sessions/               # Session storage
│   │   └── tests/                  # Unit tests
│   ├── routes/
│   │   └── chat.py                 # Chat API endpoints
│   ├── main.py                     # FastAPI application
│   └── requirements.txt            # Python dependencies
├── server/
│   └── server_final.py             # Original Flask server
├── static/
│   ├── index.html                  # Main page
│   ├── graduate.html               # Graduate recommendations
│   └── undergraduate.html          # Undergraduate recommendations
├── data/
│   └── programs.csv                # University program catalog
├── docs/
│   └── faq.csv                     # FAQ knowledge base
├── WebScraped_data/
│   └── csv/
│       └── Processed_data.csv      # Graduate admissions data
└── .env.example                    # Environment configuration template
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip
- (Optional) OpenAI API key for enhanced responses

### Installation

1. **Clone the repository**
```bash
cd University_Recommendation_System-master
```

2. **Install backend dependencies**
```bash
pip install -r backend/requirements.txt
```

3. **Configure environment variables**
```bash
# Copy example env file
copy .env.example .env

# Edit .env and add your OpenAI API key (optional)
# OPENAI_API_KEY=your_key_here
```

4. **Build the knowledge base**
```bash
# This creates the FAISS index from your data
python backend/chatbot/knowledge_builder.py --build

# For local-only mode (no OpenAI):
python backend/chatbot/knowledge_builder.py --build --force-local
```

### Running the Application

#### Option A: FastAPI Backend (with Chatbot)
```bash
# Start FastAPI server
uvicorn backend.main:app --reload --port 8000

# API will be available at:
# - http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - Chat API: http://localhost:8000/chat
```

#### Option B: Original Flask Server (without Chatbot)
```bash
cd server
python server_final.py

# Server will be available at:
# http://localhost:5000
```

## 📡 Chat API Endpoints

### POST /chat/start
Create a new chat session.

**Request:**
```json
{
  "user_id": "user123",
  "user_profile": {
    "gpa": 3.7,
    "gre": 320,
    "preferred_countries": ["USA", "Canada"]
  }
}
```

**Response:**
```json
{
  "session_id": "uuid-here",
  "message": "Chat session created successfully"
}
```

### POST /chat/message
Send a message and get AI response.

**Request:**
```json
{
  "session_id": "uuid-here",
  "message": "What GRE score do I need for Stanford?",
  "user_profile": {
    "gpa": 3.5,
    "gre": 315
  }
}
```

**Response:**
```json
{
  "reply": "For Stanford's CS program, the average GRE score...",
  "sources": [
    {
      "id": "p001",
      "source": "Program Catalog",
      "excerpt": "Stanford University MS in Computer Science...",
      "url": "https://cs.stanford.edu",
      "university": "Stanford University",
      "program": "MS in Computer Science"
    }
  ],
  "confidence": "High",
  "session_id": "uuid-here",
  "suggestions": [
    "What are the application deadlines?",
    "Tell me about scholarships"
  ]
}
```

### POST /chat/reset
Reset conversation history.

**Request:**
```json
{
  "session_id": "uuid-here"
}
```

### GET /chat/history/{session_id}
Get conversation history.

**Response:**
```json
{
  "session_id": "uuid-here",
  "messages": [...],
  "session_info": {
    "created_at": "2024-01-01T00:00:00",
    "message_count": 10
  }
}
```

### GET /chat/health
Check chatbot health status.

**Response:**
```json
{
  "overall": "healthy",
  "components": {
    "rag_index": {"status": "healthy"},
    "llm": {"status": "healthy", "mode": "openai"},
    "sessions": {"status": "healthy", "active_sessions": 5}
  }
}
```

## 🧪 Testing

### Run Unit Tests
```bash
# Run all tests
pytest backend/chatbot/tests/ -v

# Run specific test file
pytest backend/chatbot/tests/test_rag.py -v
pytest backend/chatbot/tests/test_endpoints.py -v

# Run with coverage
pytest backend/chatbot/tests/ --cov=backend/chatbot --cov-report=html
```

### Test Knowledge Base Query
```bash
python backend/chatbot/knowledge_builder.py --test-query "What GRE score do I need?"
```

### Manual API Testing
```bash
# Start a chat session
curl -X POST http://localhost:8000/chat/start \
  -H "Content-Type: application/json" \
  -d '{"user_id":"test"}'

# Send a message
curl -X POST http://localhost:8000/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "session_id":"<session-id-from-above>",
    "message":"What GRE score do I need for Stanford?"
  }'
```

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key (optional) | None |
| `LLM_MODEL` | LLM model name | `gpt-4o-mini` |
| `OPENAI_EMBED_MODEL` | OpenAI embedding model | `text-embedding-3-small` |
| `EMBED_MODEL` | Local embedding model | `all-MiniLM-L6-v2` |
| `MAX_HISTORY_LENGTH` | Max messages per session | `20` |
| `SESSION_TTL_HOURS` | Session expiration | `24` |
| `LOG_LEVEL` | Logging level | `INFO` |

### Local-Only Mode

To run without OpenAI (fully offline):

1. Don't set `OPENAI_API_KEY` in `.env`
2. Build knowledge base with `--force-local` flag
3. System will use sentence-transformers for embeddings
4. Responses will use template-based generation

**Performance**: Local mode works well but produces less natural responses compared to OpenAI.

## 📊 Knowledge Base

### Data Sources

1. **Graduate Admissions Data** (`WebScraped_data/csv/Processed_data.csv`)
   - 25,000+ admission records
   - GRE scores, GPA, and university outcomes
   - Grouped by university for statistics

2. **Program Catalog** (`data/programs.csv`)
   - 30+ university programs
   - Includes: tuition, requirements, descriptions, URLs
   - Covers USA, Canada, Europe, Asia

3. **FAQ** (`docs/faq.csv`)
   - 15+ common questions
   - Categories: admissions, scholarships, visa, application process
   - Expert-curated answers

### Rebuilding the Index

After modifying data sources:

```bash
python backend/chatbot/knowledge_builder.py --build
```

This will:
- Load and preprocess all data
- Generate embeddings
- Build FAISS index
- Save metadata

**Time**: ~2-5 minutes depending on data size and embedding method.

## 🔒 Security & Privacy

### Input Sanitization
- User messages are sanitized to prevent prompt injection
- Maximum message length: 2000 characters
- Control characters removed

### Rate Limiting
- Basic per-session rate limiting (50 requests/session)
- Expired sessions auto-cleaned after 24 hours

### Data Privacy
- Sessions stored locally with TTL
- No user data sent to external services (except OpenAI if configured)
- Session data deleted after expiration

### Disclaimers
All chatbot responses include:
> "This advice is informational only. Verify with official sources."

## 🐛 Troubleshooting

### Knowledge Base Not Found
```
Error: FAISS index not found
```
**Solution:** Run `python backend/chatbot/knowledge_builder.py --build`

### OpenAI API Errors
```
Error: OpenAI API key not configured
```
**Solution:** 
1. Add `OPENAI_API_KEY` to `.env`
2. Or use local mode (system will auto-fallback)

### Import Errors
```
ModuleNotFoundError: No module named 'faiss'
```
**Solution:** 
```bash
pip install faiss-cpu sentence-transformers openai
```

### Memory Issues
If embedding generation fails due to memory:
- Reduce batch size in `knowledge_builder.py`
- Use CPU-only FAISS (`faiss-cpu` instead of `faiss-gpu`)
- Process data in smaller chunks

## 📈 Performance

### Typical Response Times
- **Retrieval**: 50-200ms (FAISS search)
- **OpenAI Response**: 1-3 seconds
- **Local Fallback**: 200-500ms
- **End-to-End**: 1.5-4 seconds

### Scalability
- Knowledge base: Up to 100K documents
- Concurrent users: 50-100 (with proper server setup)
- Session storage: In-memory with disk persistence

## 🎯 Use Cases

### For Students
- "What GRE score do I need for Stanford?"
- "Tell me about scholarships for international students"
- "How long does it take to get a student visa?"
- "Should I apply for MS or PhD?"
- "Recommend universities for my profile (GPA: 3.5, GRE: 315)"

### For Counselors
- Provide quick, consistent information to students
- Reduce repetitive questions
- 24/7 availability
- Source citations for verification

## 🔮 Future Enhancements

- [ ] React frontend for chatbot UI
- [ ] User authentication and persistent profiles
- [ ] Program comparison features
- [ ] Application timeline tracking
- [ ] Document upload and analysis (SOP review)
- [ ] Multi-language support
- [ ] Advanced analytics dashboard
- [ ] Integration with university APIs

## 📝 Development

### Project Structure
- **Backend**: FastAPI for async API, modular chatbot components
- **Knowledge Base**: FAISS for vector search, supports multiple data sources
- **LLM**: OpenAI primary, local fallback for offline use
- **Testing**: Pytest with mocks for fast, reliable tests

### Adding New Data Sources

1. Create CSV with columns: `text`, `source`, `type`, `metadata`
2. Add loader function in `knowledge_builder.py`
3. Rebuild index

### Customizing LLM Behavior

Edit `agent.py` → `build_system_prompt()` to modify:
- Response format
- Tone and style
- Instructions
- Context handling

## 📄 License

This project is for educational purposes. Verify all university information with official sources.

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

## 📧 Support

For issues or questions:
1. Check troubleshooting section
2. Review API documentation at `/docs`
3. Test with `--test-query` flag
4. Check health endpoint `/chat/health`

---

**Version**: 2.0.0  
**Last Updated**: December 2025  
**Status**: Production-Ready with Chatbot Feature

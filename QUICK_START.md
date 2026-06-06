# University Recommendation System - Quick Start Guide

## ✅ Setup Complete!

Your chatbot system is now configured and ready to use. The knowledge base has been built with **172 documents** covering:
- University programs
- Graduate admissions data
- FAQs

## 🚀 How to Run the System

### Option 1: Using the Batch File (Easiest)
Double-click `start_server.bat` in the project folder

### Option 2: Using Command Line
```bash
# Activate virtual environment
.venv\Scripts\activate

# Start the server
python -m uvicorn backend.main:app --port 8000
```

## 🌐 Access the Chatbot

Once the server is running, you can access it at:

### **Main Interfaces:**
- **API Documentation (Interactive)**: http://localhost:8000/docs
- **Alternative API Docs**: http://localhost:8000/redoc
- **HTML Chatbot Interface**: http://localhost:8000/static/index.html
- **Graduate Program Page**: http://localhost:8000/static/graduate.html
- **Undergraduate Page**: http://localhost:8000/static/undergraduate.html

### **API Endpoints:**
- Health Check: `GET http://localhost:8000/chat/health`
- Start Session: `POST http://localhost:8000/chat/start`
- Send Message: `POST http://localhost:8000/chat/message`
- Session History: `GET http://localhost:8000/chat/history/{session_id}`

## 💬 Testing the Chatbot

### Using the Interactive API (Recommended for Testing)
1. Open http://localhost:8000/docs
2. Click on **POST /chat/start**
3. Click "Try it out" and "Execute"
4. Copy the `session_id` from the response
5. Click on **POST /chat/message**
6. Click "Try it out"
7. Paste your `session_id` and enter a message like:
   - "What programs does MIT offer?"
   - "What GRE score do I need for Stanford?"
   - "Tell me about computer science programs"
8. Click "Execute" to see the response

### Using Python
```python
import requests

# Start a session
response = requests.post('http://localhost:8000/chat/start', json={})
session_id = response.json()['session_id']

# Send a message
response = requests.post('http://localhost:8000/chat/message', json={
    'session_id': session_id,
    'message': 'What programs does MIT offer?'
})

print(response.json()['response'])
```

### Using cURL
```bash
# Start session
curl -X POST http://localhost:8000/chat/start -H "Content-Type: application/json" -d "{}"

# Send message (replace SESSION_ID with actual session ID)
curl -X POST http://localhost:8000/chat/message -H "Content-Type: application/json" -d "{\"session_id\": \"SESSION_ID\", \"message\": \"What programs does MIT offer?\"}"
```

## 📊 What the System Does

1. **Retrieval-Augmented Generation (RAG)**: Uses FAISS vector search to find relevant information from the knowledge base
2. **Context-Aware**: Maintains conversation history for each session
3. **Natural Responses**: Generates helpful, informative responses based on university data
4. **Multi-Source**: Combines data from programs, admissions statistics, and FAQs

## 🛠️ Troubleshooting

### Server won't start
- Make sure port 8000 is not in use
- Check that the virtual environment is activated
- Verify all dependencies are installed: `pip install -r backend/requirements.txt`

### "FAISS index not found" error
Run: `python backend/chatbot/knowledge_builder.py --build`

### Slow responses
This is normal for the first query as models load. Subsequent queries will be faster.

## 📁 Project Structure
```
FYP/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── requirements.txt     # Python dependencies
│   └── chatbot/
│       ├── agent.py         # Chatbot logic
│       ├── rag.py          # RAG implementation
│       ├── embeddings.py   # Embedding generation
│       └── index/          # FAISS vector database
├── data/                   # University program data
├── docs/                   # FAQ documents
├── static/                 # HTML interfaces
└── start_server.bat       # Quick start script
```

## 🎯 Next Steps

1. **Test the chatbot** using the interactive API docs
2. **Try different queries** to see how it responds
3. **Check the HTML interface** for a more user-friendly experience
4. **Review the code** in `backend/chatbot/` to understand how it works

## 📞 Support

If you encounter any issues:
1. Check the terminal output for error messages
2. Verify the knowledge base was built successfully
3. Make sure all dependencies are installed
4. Check that you're using Python 3.8 or higher

---

**Server Status**: ✅ Running on http://localhost:8000
**Knowledge Base**: ✅ 172 documents indexed
**Ready**: ✅ Start chatting!

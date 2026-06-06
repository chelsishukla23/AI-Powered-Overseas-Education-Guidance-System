# 🎓 University Recommendation System - User Guide

## 🚀 System Overview

Your system has **TWO servers** running together:

### 1. FastAPI Server (Port 8000) - Chatbot & UI
- **URL:** http://localhost:8000
- **Features:**
  - AI Chatbot interface
  - Modern UI pages
  - API documentation
  
### 2. Flask Server (Port 5000) - Prediction Models
- **URL:** http://localhost:5000  
- **Features:**
  - KNN-based university recommendations
  - Graduate program predictions (GRE scores)
  - Undergraduate program predictions (SAT scores)

---

## 📍 Where to Access Everything

### 🏠 Main Landing Page
**URL:** http://localhost:8000/

Shows all available options with navigation cards

---

### 🤖 AI Chatbot (NEW!)
**URL:** http://localhost:8000/chatbot

**What you can do:**
- Ask questions about universities
- Get information about programs
- Learn about admission requirements
- Ask about GRE/SAT scores
- Get scholarship information
- Ask about application processes

**Example questions:**
- "What are the top universities for Computer Science?"
- "What GRE score do I need for MIT?"
- "Tell me about scholarships for international students"
- "Which universities accept a 1400 SAT score?"
- "What is the average GPA for Stanford graduate programs?"

---

### 🎓 Undergraduate Recommendations (Prediction Model)
**URL:** http://localhost:8000/undergraduate

**How to use:**
1. Enter your SAT score (e.g., 1400)
2. Enter maximum tuition budget (e.g., 50000)
3. Click "Get Recommendations"
4. System uses **KNN algorithm** to find matching universities

**Backend:** Processes on Flask server (port 5000)

---

### 🎓 Graduate Recommendations (Prediction Model)
**URL:** http://localhost:8000/graduate

**How to use:**
1. Enter GRE Verbal score (130-170)
2. Enter GRE Quantitative score (130-170)
3. Enter GRE Analytical Writing score (0-6)
4. Enter Undergraduate GPA (0-4.0)
5. Click "Get Recommendations"
6. System uses **KNN algorithm** to find matching universities

**Backend:** Processes on Flask server (port 5000)

---

## 🔄 How the Two Systems Work Together

```
┌─────────────────────────────────────┐
│   FastAPI Server (Port 8000)        │
│   - Modern UI                        │
│   - AI Chatbot with RAG              │
│   - Navigation pages                 │
└──────────────┬──────────────────────┘
               │
               │ Form submissions
               │ (undergraduate/graduate)
               ↓
┌─────────────────────────────────────┐
│   Flask Server (Port 5000)          │
│   - KNN Prediction Models            │
│   - University matching algorithm    │
│   - Undergraduate recommendations    │
│   - Graduate recommendations         │
└─────────────────────────────────────┘
```

---

## 💡 Key Differences

| Feature | AI Chatbot | Prediction Models |
|---------|------------|-------------------|
| **Type** | Conversational AI | Algorithm-based |
| **Input** | Natural language questions | Specific scores |
| **Output** | Answers with sources | List of matching universities |
| **Technology** | RAG + FAISS + LLM | KNN algorithm |
| **Best for** | Exploration, questions, guidance | Specific university matching |

---

## 🎯 When to Use What?

### Use the **AI Chatbot** when you want to:
- ✅ Ask general questions
- ✅ Explore options
- ✅ Learn about requirements
- ✅ Get guidance on applications
- ✅ Compare universities
- ✅ Understand admission processes

### Use the **Prediction Models** when you want to:
- ✅ Get specific university matches based on your scores
- ✅ See which universities fit your profile
- ✅ Get data-driven recommendations
- ✅ Compare your scores against university requirements

---

## 🛠️ Starting the Servers

Both servers should be running in separate PowerShell windows:

### Start FastAPI Server (Port 8000):
```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.main:app --reload --port 8000
```

### Start Flask Server (Port 5000):
```powershell
.\.venv\Scripts\Activate.ps1
python server/server_final.py
```

---

## 📊 API Documentation

**FastAPI Docs:** http://localhost:8000/docs
- Interactive API testing
- All chatbot endpoints
- Request/response schemas

---

## 🔧 Troubleshooting

### Chatbot not responding?
- ✅ Check if FastAPI server is running on port 8000
- ✅ Check browser console for errors (F12)
- ✅ Verify knowledge base is built

### Predictions not working?
- ✅ Check if Flask server is running on port 5000
- ✅ Ensure data files are in WebScraped_data/csv/
- ✅ Check terminal for error messages

### Both servers on same port?
- ✅ Make sure one is on 8000, other on 5000
- ✅ Stop conflicting processes if needed

---

## 📝 Quick Links

- **Home:** http://localhost:8000/
- **AI Chatbot:** http://localhost:8000/chatbot
- **Undergraduate:** http://localhost:8000/undergraduate
- **Graduate:** http://localhost:8000/graduate
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

---

## 🎉 Tips for Best Experience

1. **Start with the Chatbot** to explore and ask questions
2. **Use Prediction Models** when you have your test scores ready
3. **Try suggestions** in the chatbot for quick answers
4. **Navigate easily** using the navigation bar on all pages
5. **Check sources** in chatbot responses for verification

---

Enjoy your complete university recommendation system! 🎓✨

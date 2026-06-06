# ✅ University Recommendation System - Now Fully Working!

## 🎉 What's Fixed

Both the **undergraduate** and **graduate** recommendation models are now fully integrated and working!

### ✅ What's Working:
1. **Graduate Model** - KNN-based recommendations using GRE scores and GPA
2. **Undergraduate Model** - Scoring algorithm using SAT scores and tuition budget
3. **AI Chatbot** - RAG-powered conversational assistant
4. **All integrated in ONE server** - No need for multiple servers

---

## 🚀 How to Use the System

### Starting the Server

**Option 1: Using the batch file**
```bash
# Double-click this file:
start_server.bat
```

**Option 2: Using command line**
```bash
# Activate virtual environment
.venv\Scripts\activate

# Start the unified server
python -m uvicorn backend.main:app --port 8000 --host 0.0.0.0
```

---

## 🌐 Access the Application

### Main Pages:
- **Home Page**: http://localhost:8000/
- **Undergraduate Recommendations**: http://localhost:8000/undergraduate
- **Graduate Recommendations**: http://localhost:8000/graduate
- **AI Chatbot**: http://localhost:8000/chatbot
- **API Documentation**: http://localhost:8000/docs

---

## 📊 How Each Model Works

### 1. Graduate Model (GRE-based)

**Algorithm**: K-Nearest Neighbors (KNN)

**Input Fields**:
- GRE Verbal Score (130-170)
- GRE Quantitative Score (130-170)
- GRE Analytical Writing Score (0-6)
- Cumulative Undergraduate GPA (0-4.0)

**How it works**:
1. Loads 25,808+ graduate admission records
2. Calculates Euclidean distance between your scores and all university data
3. Finds the 7 nearest neighbors
4. Returns top 5 most frequently appearing universities

**Example**:
- Input: GRE V=160, Q=165, W=4.5, GPA=3.7
- Output: Top 5 universities best matched to your profile

**Access**: http://localhost:8000/graduate

---

### 2. Undergraduate Model (SAT-based)

**Algorithm**: Multi-factor Scoring

**Input Fields**:
- SAT Score (400-1600)
- Maximum Tuition Budget (in USD)

**How it works**:
1. Loads 1,362+ undergraduate university data
2. Filters universities where:
   - Your SAT ≥ 90% of university's average SAT
   - Tuition ≤ Your maximum budget
3. Scores each university based on:
   - SAT match (40%)
   - Acceptance rate (35%)
   - Tuition affordability (15%)
   - University ranking (10%)
4. Returns top 5 highest-scoring universities

**Example**:
- Input: SAT=1400, Max Tuition=$50,000
- Output: Top 5 universities you can afford with good chances

**Access**: http://localhost:8000/undergraduate

---

### 3. AI Chatbot (RAG-powered)

**Technology**: Retrieval-Augmented Generation

**Features**:
- Conversational interface
- Context-aware responses
- Knowledge from 172 documents including:
  - University program data
  - Graduate admissions statistics
  - FAQs
- Session management (1-hour sessions)

**Example Questions**:
- "What programs does MIT offer?"
- "What GRE score do I need for Stanford?"
- "Tell me about scholarships"
- "Compare Berkeley and CMU for CS"

**Access**: http://localhost:8000/chatbot

---

## 🧪 Testing the Models

Run the test script to verify everything works:

```bash
python test_recommendations.py
```

Expected output:
```
✅ Graduate model working!
✅ Recommendations generated successfully!
✅ Undergraduate model working!
✅ Recommendations generated successfully!
✅ Both endpoints registered in API!
```

---

## 📈 Performance

### Graduate Model:
- **Data**: 25,808 records
- **Load Time**: ~0.16 seconds (first request)
- **Response Time**: ~0.23 seconds
- **Cached**: Yes (loaded once, reused)

### Undergraduate Model:
- **Data**: 1,362 universities
- **Load Time**: ~3.6 seconds (first request)
- **Response Time**: <1 second (subsequent)
- **Cached**: Yes (loaded once, reused)

### AI Chatbot:
- **Knowledge Base**: 172 documents
- **First Response**: ~20 seconds (model loading)
- **Subsequent**: <1 second
- **Index**: FAISS (384-dimensional vectors)

---

## 🔧 Technical Architecture

### Unified Server (Port 8000)
```
FastAPI Application
├── /chat/* - Chatbot API (routes/chat.py)
├── /graduatealgo - Graduate recommendations (routes/recommendations.py)
├── /undergraduatealgo - Undergraduate recommendations (routes/recommendations.py)
├── /graduate - Graduate form page
├── /undergraduate - Undergraduate form page
├── /chatbot - AI chatbot interface
└── /docs - Interactive API documentation
```

### Data Sources:
- **Graduate**: `WebScraped_data/csv/Processed_data.csv`
- **Undergraduate**: `WebScraped_data/csv/Undergrad/MERGED2016_17_PP.csv`
- **Chatbot Knowledge**: 
  - `data/programs.csv`
  - `WebScraped_data/csv/Processed_data.csv`
  - `docs/faq.csv`

---

## 💡 Usage Tips

### For Best Results:

**Graduate Model**:
- Enter your actual GRE scores and GPA
- Results are based on admitted student profiles
- Consider applying to mix of reaches and safeties

**Undergraduate Model**:
- Be realistic with budget constraints
- System allows 10% below average SAT for matches
- Check acceptance rates for realistic chances

**AI Chatbot**:
- Ask specific questions for best results
- Use follow-up questions to drill down
- Chatbot has context from your conversation

---

## 🎯 Next Steps

1. **Try the Graduate Model**:
   - Go to http://localhost:8000/graduate
   - Enter your GRE scores and GPA
   - Get personalized recommendations

2. **Try the Undergraduate Model**:
   - Go to http://localhost:8000/undergraduate
   - Enter your SAT score and budget
   - See which universities match

3. **Ask the AI Chatbot**:
   - Go to http://localhost:8000/chatbot
   - Ask about specific universities
   - Get detailed information

4. **Explore the API**:
   - Go to http://localhost:8000/docs
   - See all available endpoints
   - Try them interactively

---

## ⚡ Quick Examples

### Graduate Search (via browser):
```
http://localhost:8000/graduate
Fill form: GRE V=160, Q=165, W=4.5, GPA=3.7
Click "Get Recommendations"
```

### Undergraduate Search (via browser):
```
http://localhost:8000/undergraduate
Fill form: SAT=1400, Tuition=$50000
Click "Get Recommendations"
```

### Using API directly (via curl):
```bash
# Graduate
curl "http://localhost:8000/graduatealgo?greV=160&greQ=165&greA=4.5&cgpa=3.7"

# Undergraduate
curl "http://localhost:8000/undergraduatealgo?sat=1400&tution=50000"
```

---

## 📞 Troubleshooting

### Server won't start?
- Check if port 8000 is already in use
- Make sure virtual environment is activated
- Verify all dependencies installed

### No recommendations returned?
- **Graduate**: Check if GRE scores are in valid range (130-170, 0-6, 0-4.0)
- **Undergraduate**: Try increasing tuition budget or lowering SAT requirement

### Slow response?
- First request loads data into cache (one-time delay)
- Subsequent requests are much faster
- This is normal behavior

---

## 🎓 System Status

✅ **Graduate Model**: Working (25,808 records loaded)
✅ **Undergraduate Model**: Working (1,362 universities loaded)
✅ **AI Chatbot**: Working (172 documents indexed)
✅ **API Server**: Running on port 8000
✅ **All features integrated**: Single unified server

**You're all set!** 🚀

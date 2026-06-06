# 🎓 Admission Readiness Analysis System

> **AI-Powered SOP and Resume Analysis with Sentiment Scoring**

A comprehensive end-to-end pipeline for analyzing Statement of Purpose (SOP) and Resume documents to provide admission readiness scores and personalized insights for overseas education guidance.

---

## 🌟 What It Does

This system analyzes student application materials and provides:

- **📊 Unified Admission Score (0-100)** - Overall readiness assessment
- **🧠 SOP Analysis** - Motivation, goal clarity, confidence, positivity scoring
- **📝 Resume Analysis** - Action verbs, impact words, quantification detection
- **💡 Personalized Insights** - Specific improvement suggestions
- **🎯 University Probabilities** - Admission chances per university
- **🌍 Visa Adjustments** - Country-specific factors

---

## ⚡ Quick Start (3 Steps)

### 1. Install
```bash
cd backend
pip install -r requirements.txt
```

### 2. Run
```bash
uvicorn backend.main:app --reload --port 8000
```

### 3. Test
```bash
# Open API docs
http://localhost:8000/docs

# Or run test
python test_admission_analysis.py
```

**That's it! You're ready to analyze! 🚀**

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [QUICKSTART_ADMISSION.md](QUICKSTART_ADMISSION.md) | **Start here** - Installation & basic usage |
| [ADMISSION_ANALYSIS_DOCUMENTATION.md](ADMISSION_ANALYSIS_DOCUMENTATION.md) | Complete technical documentation |
| [IMPLEMENTATION_COMPLETE.md](IMPLEMENTATION_COMPLETE.md) | Implementation details & architecture |
| API Docs | http://localhost:8000/docs (when running) |

---

## 🎯 Key Features

### 🧠 AI-Powered Analysis
- **Transformer-based NLP** using DistilBERT
- Sentence-level sentiment analysis
- Context-aware language understanding
- Pattern matching for structured data

### 📊 Comprehensive Scoring
- **SOP**: Motivation, goal clarity, confidence, positivity (0-100 each)
- **Resume**: Action verbs, impact words, quantifications
- **Academic**: GPA, GRE/SAT, TOEFL/IELTS integration
- **Visa**: Country-specific policy adjustments

### 💡 Explainable Insights
- Highlighted strong/weak sentences
- Specific improvement suggestions
- Prioritized action plan
- Score breakdowns with explanations

### 🔒 Production-Ready
- Comprehensive error handling
- Logging and health checks
- API documentation (auto-generated)
- Security (file validation, CORS, size limits)

---

## 📁 Project Structure

```
backend/
├── main.py                          # FastAPI application
├── requirements.txt                 # Dependencies
│
├── routes/
│   ├── chat.py                     # Chatbot routes
│   ├── recommendations.py          # University recommendations
│   └── admission.py                # ✨ NEW: Admission analysis
│
└── admission_analysis/              # ✨ NEW: Analysis module
    ├── pipeline.py                 # Main orchestrator
    ├── file_handler.py             # File validation
    ├── text_extractor.py           # PDF/DOCX extraction
    ├── sop_analyzer.py             # SOP NLP analysis
    ├── resume_analyzer.py          # Resume analysis
    ├── score_calculator.py         # Score calculation
    └── insight_generator.py        # Insights & suggestions

Test Scripts:
├── test_admission_analysis.py      # Pipeline test
└── test_api_examples.py            # API usage examples
```

---

## 🚀 API Endpoints

### POST `/admission/analyze`
Analyze with file uploads (PDF/DOCX/TXT)

**Request:**
```bash
curl -X POST "http://localhost:8000/admission/analyze" \
  -F "sop_file=@sop.pdf" \
  -F "resume_file=@resume.pdf" \
  -F "gpa=3.8" \
  -F "gre_total=320" \
  -F "toefl=105" \
  -F "target_countries=USA,Canada"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "unified_score": 78.5,
    "category": "Safe",
    "scores": { "sop": 75, "resume": 82, "academic": 88 },
    "insights": { "strengths": [...], "improvements": [...] }
  }
}
```

### POST `/admission/analyze-text`
Analyze with JSON text (no files)

### GET `/admission/health`
Service health check

### GET `/admission/info`
Service capabilities info

**Full API docs:** http://localhost:8000/docs

---

## 💻 Usage Examples

### Python
```python
import requests

response = requests.post(
    "http://localhost:8000/admission/analyze-text",
    json={
        "sop_text": "My passion for AI...",
        "resume_text": "EDUCATION\nMIT\n...",
        "gpa": 3.8,
        "gre_total": 320,
        "target_countries": ["USA", "Canada"]
    }
)

result = response.json()
print(f"Score: {result['data']['unified_score']}/100")
```

### JavaScript
```javascript
const formData = new FormData();
formData.append('sop_file', sopFile);
formData.append('resume_file', resumeFile);
formData.append('gpa', '3.8');

const response = await fetch('/admission/analyze', {
    method: 'POST',
    body: formData
});

const data = await response.json();
```

---

## 📊 Understanding Results

### Unified Score Categories

| Score | Category | Admission Probability | Color |
|-------|----------|----------------------|-------|
| 75-100 | **Safe** | 75-90% | 🟢 Green |
| 60-74 | **Target** | 50-75% | 🟡 Yellow |
| 0-59 | **Ambitious** | 20-50% | 🟠 Orange |

### Component Scores

- **SOP (20% weight)**
  - Motivation strength (0-100)
  - Goal clarity (0-100)
  - Confidence tone (0-100)
  - Positivity (0-100)

- **Resume (20% weight)**
  - Action verbs count
  - Impact words count
  - Quantifications found
  - Professional tone rating

- **Academic (50% weight)**
  - GPA normalized (0-100)
  - GRE/SAT normalized (0-100)
  - TOEFL/IELTS normalized (0-100)

- **Visa Adjustment (10% weight)**
  - Country-specific factors

---

## 🛠️ Configuration

Default weights can be customized:

```python
custom_weights = {
    "sop": 0.25,           # Increase SOP importance
    "resume": 0.25,        # Increase Resume importance
    "gpa": 0.20,           # Decrease GPA importance
    "test_scores": 0.20,   # Decrease test importance
    "visa_adjustment": 0.10
}

# Pass to pipeline
result = pipeline.analyze(..., custom_weights=custom_weights)
```

Visa factors by country:
```python
{
    "USA": 1.0,        # Baseline
    "UK": 1.05,        # +5% easier
    "Canada": 1.08,    # +8% easier
    "Germany": 1.10,   # +10% easier
    "Singapore": 0.95, # -5% harder
}
```

---

## 🔍 Technical Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | FastAPI, Python 3.8+ |
| **NLP** | Transformers (DistilBERT), PyTorch |
| **Document Processing** | PyPDF2, python-docx, pdfplumber |
| **Scoring** | NumPy, Custom algorithms |
| **API** | REST, JSON, OpenAPI 3.0 |

---

## 📋 Requirements

### System Requirements
- Python 3.8 or higher
- 2GB RAM minimum (4GB recommended for transformers)
- Internet connection (for first-time model download)

### Python Dependencies
```
fastapi>=0.104.1
uvicorn>=0.24.0
transformers>=4.35.0
torch>=2.1.0
PyPDF2>=3.0.1
python-docx>=1.1.0
pdfplumber>=0.10.3
numpy>=1.24.3
```

Install all:
```bash
pip install -r backend/requirements.txt
```

---

## 🧪 Testing

### Run Pipeline Test
```bash
python test_admission_analysis.py
```

Output:
```
✅ ANALYSIS RESULTS
🎯 UNIFIED SCORE: 78.5/100
📊 Category: Safe
💪 STRENGTHS:
  1. Strong overall profile (Score: 78/100)
  2. Compelling SOP demonstrating clear goals
  ...
```

### Run API Examples
```bash
python test_api_examples.py
```

### Interactive Testing
Use Swagger UI: http://localhost:8000/docs

---

## 🐛 Troubleshooting

### Common Issues

**Issue:** "transformers not found"
```bash
pip install transformers torch
```

**Issue:** "PyPDF2 not found"
```bash
pip install PyPDF2 pdfplumber
```

**Issue:** Server won't start
```bash
# Check if port is in use
netstat -ano | findstr :8000

# Use different port
uvicorn backend.main:app --port 8001
```

**Issue:** PDF extraction fails
- PDF might be scanned (image-based)
- Try OCR or copy text manually
- System will automatically try pdfplumber as fallback

---

## 🎨 Frontend Integration

The API returns JSON ready for UI:

```javascript
// React example
const [result, setResult] = useState(null);

const analyzeDocuments = async (files, academicData) => {
  const formData = new FormData();
  formData.append('sop_file', files.sop);
  formData.append('resume_file', files.resume);
  Object.entries(academicData).forEach(([key, value]) => {
    formData.append(key, value);
  });
  
  const response = await fetch('/admission/analyze', {
    method: 'POST',
    body: formData
  });
  
  const data = await response.json();
  setResult(data.data);
};

// Display
<div>
  <h2>{result.unified_score}/100</h2>
  <span className={result.category.toLowerCase()}>
    {result.category}
  </span>
  <ul>
    {result.insights.strengths.map(s => <li>{s}</li>)}
  </ul>
</div>
```

---

## 📈 Roadmap

Future enhancements:
- [ ] Multi-language support
- [ ] Custom ML model fine-tuning
- [ ] Batch processing
- [ ] PDF report generation
- [ ] Integration with university databases
- [ ] Historical tracking

---

## 🤝 Contributing

This module is part of the AI-Powered Overseas Education Guidance System.

---

## 📄 License

Part of FYP (Final Year Project) - Educational purposes.

---

## 📞 Support & Documentation

- 📖 [Quick Start Guide](QUICKSTART_ADMISSION.md)
- 📚 [Full Documentation](ADMISSION_ANALYSIS_DOCUMENTATION.md)
- 🔧 [Implementation Details](IMPLEMENTATION_COMPLETE.md)
- 🌐 API Docs: http://localhost:8000/docs
- 🏗️ [Architecture Diagrams](architecture_diagrams.py)

---

## ✅ Status

**✅ Implementation Complete**

All 10 pipeline stages implemented:
1. ✅ File Upload & Validation
2. ✅ Text Extraction
3. ✅ SOP NLP Processing
4. ✅ Resume NLP Processing
5. ✅ Text Score Generation
6. ✅ Academic Score Combination
7. ✅ Visa Policy Adjustment
8. ✅ Unified Score Calculation
9. ✅ Insights & Suggestions
10. ✅ Frontend JSON Output

**Ready for production deployment! 🚀**

---

**Built with ❤️ using FastAPI, Transformers (DistilBERT), and Python**


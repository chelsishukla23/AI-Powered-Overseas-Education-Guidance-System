# Admission Readiness Analysis Module

## Overview

A comprehensive AI-powered system for analyzing Statement of Purpose (SOP) and Resume documents to provide admission readiness scores and personalized insights for overseas education guidance.

## 🌟 Features

### 1. **File Upload & Validation**
- Supports PDF, DOCX, and TXT formats
- File size and type validation
- Support for both file uploads and pasted text
- Robust error handling

### 2. **Text Extraction**
- PDF text extraction with fallback for scanned documents
- DOCX extraction preserving structure
- Graceful handling of malformed files
- Text cleaning and normalization

### 3. **SOP NLP Analysis**
- **Transformer-based sentiment analysis** (DistilBERT)
- Sentence-level sentiment scoring
- **Motivation strength detection** (0-100)
- **Goal clarity assessment** (0-100)
- **Confidence tone analysis** (0-100)
- **Positivity scoring** (0-100)
- Strong and weak sentence highlighting
- Overall tone assessment

### 4. **Resume NLP Analysis**
- Section segmentation (Skills, Experience, Projects, Education)
- Professional tone assessment
- **Action verb detection** (Led, Developed, Achieved, etc.)
- **Impact word identification** (Significant, Strategic, Innovative)
- **Quantification detection** (percentages, metrics, numbers)
- Section-wise scoring
- Weak language flagging

### 5. **Text Score Generation**
- Normalized scores (0-100) for SOP and Resume
- Component-wise sub-scores
- Explainable scoring breakdown

### 6. **Academic Score Combination**
- GPA normalization (multiple scales supported)
- GRE score integration (Verbal + Quantitative)
- TOEFL/IELTS English proficiency scoring
- SAT scores for undergraduate programs
- Weighted aggregation (configurable)

### 7. **Visa Policy Adjustment**
- Country-specific adjustment factors
- Configurable visa difficulty ratings
- Support for multiple target countries
- Transparent adjustment reporting

### 8. **Unified Score Calculation**
- Final admission readiness score (0-100)
- **Categorization:**
  - **Safe** (≥75): High admission probability (75-90%)
  - **Target** (60-74): Good chances (50-75%)
  - **Ambitious** (<60): Reach schools (20-50%)
- Detailed score breakdown

### 9. **Insights & Suggestions**
- Explainable feedback on scores
- SOP improvement suggestions
- Resume enhancement recommendations
- Strength highlights
- Prioritized improvement areas
- Actionable step-by-step plan

### 10. **Frontend-Ready JSON Output**
- Structured JSON responses
- University-specific probabilities
- Score visualizations data
- Highlighted sentences
- Complete metadata

---

## 📁 Module Structure

```
backend/admission_analysis/
├── __init__.py                 # Module initialization
├── file_handler.py             # File upload and validation
├── text_extractor.py           # Text extraction from documents
├── sop_analyzer.py             # SOP NLP analysis
├── resume_analyzer.py          # Resume NLP analysis
├── score_calculator.py         # Score calculation and combination
├── insight_generator.py        # Insights and suggestions
└── pipeline.py                 # Main orchestration pipeline

backend/routes/
└── admission.py                # FastAPI routes
```

---

## 🚀 API Endpoints

### 1. `POST /admission/analyze`

Analyze admission readiness with file uploads.

**Request (multipart/form-data):**
```
sop_file: <PDF/DOCX/TXT file>
resume_file: <PDF/DOCX/TXT file>
gpa: 3.7
gre_total: 320
toefl: 105
target_countries: "USA,Canada"
program_type: "graduate"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "unified_score": 78.5,
    "category": "Safe",
    "category_description": "Strong candidate with high admission probability",
    "scores": {
      "sop": 75.2,
      "resume": 82.3,
      "academic": 88.5,
      "text_combined": 78.75
    },
    "sop_analysis": { ... },
    "resume_analysis": { ... },
    "insights": { ... },
    "university_probabilities": [ ... ]
  }
}
```

### 2. `POST /admission/analyze-text`

Analyze with JSON text-only inputs (no file uploads).

**Request:**
```json
{
  "sop_text": "My passion for computer science began...",
  "resume_text": "EDUCATION\nMIT\nComputer Science...",
  "gpa": 3.7,
  "gre_total": 320,
  "toefl": 105,
  "target_countries": ["USA", "Canada"],
  "program_type": "graduate"
}
```

### 3. `GET /admission/health`

Health check for all pipeline components.

### 4. `GET /admission/info`

Get service information and capabilities.

---

## 🔧 Configuration

The system uses configurable weights and thresholds:

### Default Weights (for Unified Score)
```python
{
  "sop": 0.20,              # 20% - Statement of Purpose
  "resume": 0.20,           # 20% - Resume/CV
  "gpa": 0.25,              # 25% - Academic Performance
  "test_scores": 0.25,      # 25% - GRE/SAT/TOEFL
  "visa_adjustment": 0.10   # 10% - Country factors
}
```

### Visa Policy Factors by Country
```python
{
  "USA": 1.0,        # Baseline
  "UK": 1.05,        # Slightly easier
  "Canada": 1.08,    # More favorable
  "Australia": 1.03,
  "Germany": 1.10,   # Very favorable
  "Singapore": 0.95, # Competitive
  "Switzerland": 0.90 # Very competitive
}
```

### Category Thresholds
```python
{
  "safe": 75,       # ≥75: Safe admits
  "target": 60,     # 60-74: Target schools
  "ambitious": 0    # <60: Ambitious/reach
}
```

---

## 🛠️ Installation & Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**Key Dependencies:**
- `transformers` - BERT/DistilBERT models
- `torch` - PyTorch for transformers
- `PyPDF2` - PDF text extraction
- `python-docx` - DOCX parsing
- `pdfplumber` - Alternative PDF extraction
- `fastapi` - API framework
- `numpy` - Numerical operations

### 2. Start the Server

```bash
# From project root
uvicorn backend.main:app --reload --port 8000
```

### 3. Test the API

```bash
# Health check
curl http://localhost:8000/admission/health

# Get info
curl http://localhost:8000/admission/info

# View API docs
# Open browser: http://localhost:8000/docs
```

---

## 📊 Pipeline Flow

```
1. File Upload
   ↓ Validate file type, size, emptiness
   
2. Text Extraction
   ↓ Extract from PDF/DOCX/TXT
   
3. SOP NLP Processing
   ↓ Sentiment, motivation, goal clarity
   
4. Resume NLP Processing
   ↓ Sections, action verbs, quantification
   
5. Text Score Generation
   ↓ Normalize to 0-100
   
6. Academic Score Combination
   ↓ GPA, GRE, TOEFL integration
   
7. Visa Policy Adjustment
   ↓ Country-specific factors
   
8. Unified Score Calculation
   ↓ Weighted combination
   
9. Insights & Suggestions
   ↓ Explainable feedback
   
10. Frontend Display
    ↓ JSON output
```

---

## 🔍 Usage Examples

### Example 1: Using Files

```python
import requests

url = "http://localhost:8000/admission/analyze"

files = {
    'sop_file': open('my_sop.pdf', 'rb'),
    'resume_file': open('my_resume.pdf', 'rb')
}

data = {
    'gpa': 3.8,
    'gre_total': 325,
    'toefl': 110,
    'target_countries': 'USA,Canada,UK',
    'program_type': 'graduate'
}

response = requests.post(url, files=files, data=data)
result = response.json()

print(f"Unified Score: {result['data']['unified_score']}")
print(f"Category: {result['data']['category']}")
```

### Example 2: Using Text

```python
import requests

url = "http://localhost:8000/admission/analyze-text"

payload = {
    "sop_text": "My passion for artificial intelligence...",
    "resume_text": "EDUCATION\nStanford University\nB.S. Computer Science...",
    "gpa": 3.9,
    "gre_verbal": 165,
    "gre_quant": 170,
    "toefl": 115,
    "target_countries": ["USA"],
    "program_type": "graduate"
}

response = requests.post(url, json=payload)
result = response.json()
```

---

## 🎯 Key Technical Features

### 1. **Transformer-Based NLP**
- Uses DistilBERT for sentiment analysis
- Sentence-level emotion detection
- Context-aware language understanding

### 2. **Explainability**
- Every score has a breakdown
- Specific feedback for each component
- Highlighted strong/weak sentences

### 3. **Modular Architecture**
- Clean separation of concerns
- Each component independently testable
- Easy to extend or modify

### 4. **Production-Ready**
- Comprehensive error handling
- Logging at every step
- Health check endpoints
- API documentation

### 5. **Ethical Safeguards**
- Scores are advisory, not deterministic
- Clear disclaimers
- Transparent methodology
- No rejection based solely on sentiment

---

## 📝 Response Structure

```json
{
  "success": true,
  "data": {
    "unified_score": 78.5,
    "category": "Safe",
    "category_description": "Strong candidate...",
    
    "scores": {
      "sop": 75.2,
      "resume": 82.3,
      "academic": 88.5
    },
    
    "score_breakdown": {
      "sop_contribution": 15.04,
      "resume_contribution": 16.46,
      "academic_contribution": 44.25,
      "visa_adjustment": 2.75
    },
    
    "sop_analysis": {
      "motivation": 78.0,
      "goal_clarity": 72.5,
      "confidence": 75.0,
      "positivity": 75.3,
      "strong_sentences": [...],
      "weak_sentences": [...]
    },
    
    "resume_analysis": {
      "action_verbs": 15,
      "impact_words": 8,
      "quantifications": 12,
      "tone": "Professional",
      "strong_points": [...],
      "improvement_areas": [...]
    },
    
    "insights": {
      "sop_feedback": {...},
      "resume_feedback": {...},
      "strengths": [...],
      "improvements": [...],
      "action_plan": [...]
    },
    
    "disclaimer": "This analysis provides guidance only..."
  }
}
```

---

## 🚨 Error Handling

The system handles:
- Invalid file formats
- Corrupted files
- Empty documents
- Missing required fields
- Scanned PDFs (image-based)
- Malformed documents
- API errors

All errors return descriptive messages:

```json
{
  "success": false,
  "error": "SOP file is empty",
  "error_type": "FileValidationError"
}
```

---

## 🔒 Security & Privacy

- Files are processed in-memory (not saved to disk)
- No persistent storage of user documents
- CORS configured for frontend access
- Input validation on all endpoints
- File size limits enforced

---

## 🎨 Frontend Integration

The API returns structured JSON ready for UI display:

```javascript
// Example React usage
const response = await fetch('/admission/analyze', {
  method: 'POST',
  body: formData
});

const data = await response.json();

// Display unified score
<div className="score">
  <h2>{data.data.unified_score}/100</h2>
  <span className={data.data.category.toLowerCase()}>
    {data.data.category}
  </span>
</div>

// Display insights
{data.data.insights.strengths.map(strength => (
  <li key={strength}>{strength}</li>
))}
```

---

## 📈 Future Enhancements

- [ ] Multi-language support
- [ ] Custom ML model fine-tuning
- [ ] University-specific requirement matching
- [ ] Batch processing for multiple applications
- [ ] Historical tracking and improvement over time
- [ ] Integration with university databases
- [ ] PDF report generation

---

## 🐛 Troubleshooting

### Issue: Transformers library not loading
**Solution:** Install with `pip install transformers torch`

### Issue: PDF extraction fails
**Solution:** Install pdfplumber: `pip install pdfplumber`

### Issue: Out of memory
**Solution:** The DistilBERT model runs on CPU by default. For large batches, consider increasing memory or using GPU.

---

## 📞 Support

For issues or questions:
1. Check API documentation at `/docs`
2. Use health check endpoint: `/admission/health`
3. Check logs for detailed error messages

---

## 📄 License

Part of the AI-Powered Overseas Education Guidance System.

---

**Built with ❤️ using FastAPI, Transformers, and Python**

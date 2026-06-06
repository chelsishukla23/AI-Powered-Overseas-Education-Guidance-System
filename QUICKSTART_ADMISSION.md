# 🚀 Quick Start Guide - Admission Readiness Analysis

## Installation (5 minutes)

### Step 1: Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

This installs:
- `transformers` - BERT models
- `torch` - Deep learning
- `PyPDF2` - PDF extraction
- `python-docx` - DOCX parsing
- `fastapi` - API framework
- And other dependencies

### Step 2: Start the Server
```bash
# From project root
uvicorn backend.main:app --reload --port 8000
```

### Step 3: Verify Installation
```bash
# Check health
curl http://localhost:8000/admission/health

# Or open in browser
http://localhost:8000/docs
```

---

## Basic Usage

### Option 1: API Documentation UI (Easiest)

1. Open http://localhost:8000/docs
2. Find `POST /admission/analyze`
3. Click "Try it out"
4. Fill in the form:
   - Upload SOP file or paste text
   - Upload Resume file or paste text
   - Enter GPA, GRE, TOEFL scores
   - Add target countries
5. Click "Execute"
6. See results below!

### Option 2: Python Script

```python
import requests

url = "http://localhost:8000/admission/analyze-text"

data = {
    "sop_text": "Your SOP text here...",
    "resume_text": "Your resume text here...",
    "gpa": 3.8,
    "gre_total": 320,
    "toefl": 105,
    "target_countries": ["USA", "Canada"],
    "program_type": "graduate"
}

response = requests.post(url, json=data)
result = response.json()

print(f"Score: {result['data']['unified_score']}/100")
print(f"Category: {result['data']['category']}")
```

### Option 3: JavaScript/Frontend

```javascript
const formData = new FormData();
formData.append('sop_file', sopFile);
formData.append('resume_file', resumeFile);
formData.append('gpa', '3.8');
formData.append('gre_total', '320');
formData.append('toefl', '105');
formData.append('target_countries', 'USA,Canada');

const response = await fetch('http://localhost:8000/admission/analyze', {
    method: 'POST',
    body: formData
});

const result = await response.json();
console.log('Score:', result.data.unified_score);
```

---

## Testing

### Run Test Script
```bash
python test_admission_analysis.py
```

This will:
- Initialize the pipeline
- Run health checks
- Analyze sample SOP and Resume
- Display complete results

### Run API Examples
```bash
python test_api_examples.py
```

---

## API Endpoints Reference

### 1. Analyze with Files
```
POST /admission/analyze
Content-Type: multipart/form-data

Files:
- sop_file (optional)
- resume_file (optional)

Fields:
- sop_text (optional, if no file)
- resume_text (optional, if no file)
- gpa (optional)
- gre_verbal, gre_quant, gre_total (optional)
- toefl or ielts (optional)
- sat (optional, for undergraduate)
- target_countries (optional, comma-separated)
- program_type (default: "graduate")
```

### 2. Analyze with JSON
```
POST /admission/analyze-text
Content-Type: application/json

{
  "sop_text": "string",
  "resume_text": "string",
  "gpa": 3.8,
  "gre_total": 320,
  "toefl": 105,
  "target_countries": ["USA"],
  "program_type": "graduate"
}
```

### 3. Health Check
```
GET /admission/health
```

### 4. Service Info
```
GET /admission/info
```

---

## Understanding the Results

### Unified Score (0-100)
- **75-100 (Safe)**: High probability of admission (75-90%)
- **60-74 (Target)**: Good chances (50-75%)
- **0-59 (Ambitious)**: Reach schools (20-50%)

### Component Scores
- **SOP Score**: Based on motivation, goal clarity, confidence, positivity
- **Resume Score**: Based on action verbs, impact words, quantifications
- **Academic Score**: Based on GPA, GRE/SAT, TOEFL/IELTS

### Insights
- **Strengths**: What's already good in your application
- **Improvements**: Areas that need work
- **Action Plan**: Step-by-step improvements

---

## Common Issues & Solutions

### Issue: "transformers not found"
```bash
pip install transformers torch
```

### Issue: "PyPDF2 not found"
```bash
pip install PyPDF2 pdfplumber
```

### Issue: "python-docx not found"
```bash
pip install python-docx
```

### Issue: Server won't start
Check if port 8000 is already in use:
```bash
# Windows
netstat -ano | findstr :8000

# Use different port
uvicorn backend.main:app --reload --port 8001
```

### Issue: PDF extraction fails
The system will automatically try pdfplumber as a fallback. If both fail, the PDF might be scanned (image-based) - try OCR or copy text manually.

---

## Quick Tips

### For Best Results:
1. **SOP should**:
   - Be at least 300 words
   - Have clear goals and motivation
   - Use confident, assertive language
   - Include specific examples

2. **Resume should**:
   - Use strong action verbs (Led, Developed, Achieved)
   - Include quantifiable metrics (%, numbers, amounts)
   - Have clear sections (Education, Experience, Skills)
   - Avoid weak phrases ("responsible for", "helped with")

### Supported File Formats:
- PDF (text-based, not scanned)
- DOCX (Microsoft Word)
- TXT (plain text)

### File Size Limits:
- Maximum: 10MB per file
- Minimum: 100 bytes

---

## Example Response Structure

```json
{
  "success": true,
  "data": {
    "unified_score": 78.5,
    "category": "Safe",
    
    "scores": {
      "sop": 75.2,
      "resume": 82.3,
      "academic": 88.5
    },
    
    "sop_analysis": {
      "motivation": 78.0,
      "goal_clarity": 72.5,
      "confidence": 75.0,
      "positivity": 75.3
    },
    
    "resume_analysis": {
      "action_verbs": 15,
      "impact_words": 8,
      "quantifications": 12
    },
    
    "insights": {
      "strengths": [...],
      "improvements": [...],
      "action_plan": [...]
    }
  }
}
```

---

## Next Steps

1. ✅ Start the server
2. ✅ Test with sample data
3. ✅ Integrate with your frontend
4. ✅ Customize weights/thresholds if needed
5. ✅ Deploy to production

---

## Support

- 📖 Full Documentation: `ADMISSION_ANALYSIS_DOCUMENTATION.md`
- 🔧 Implementation Details: `IMPLEMENTATION_COMPLETE.md`
- 🌐 API Docs (when server running): http://localhost:8000/docs
- 🧪 Test Scripts: `test_admission_analysis.py`, `test_api_examples.py`

---

**That's it! You're ready to analyze admission readiness! 🎓**

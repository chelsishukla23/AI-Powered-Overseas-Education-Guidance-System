"""
Architecture Visualization for Admission Readiness Analysis System

This file contains ASCII diagrams showing the system architecture.
"""

PIPELINE_ARCHITECTURE = """
╔════════════════════════════════════════════════════════════════════════════════╗
║                    ADMISSION READINESS ANALYSIS PIPELINE                       ║
╚════════════════════════════════════════════════════════════════════════════════╝

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              INPUT LAYER                                        │
├─────────────────────────────────────────────────────────────────────────────────┤
│  SOP File/Text    Resume File/Text    GPA    GRE/SAT    TOEFL    Countries    │
└────────────┬────────────────┬──────────────────┬────────────────────────────────┘
             │                │                  │
             ▼                ▼                  ▼
┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────────┐
│  File Handler        │  │  Text Extractor      │  │  Academic Parser         │
│  ─────────────       │  │  ───────────────     │  │  ────────────────        │
│  • Validate type     │  │  • PDF extraction    │  │  • Normalize GPA         │
│  • Check size        │  │  • DOCX parsing      │  │  • Convert scores        │
│  • Verify content    │  │  • TXT reading       │  │  • Scale to 0-100        │
└──────────┬───────────┘  └──────────┬───────────┘  └────────┬─────────────────┘
           │                         │                       │
           └─────────────────────────┴───────────────────────┘
                                     │
                                     ▼
           ┌─────────────────────────────────────────────────┐
           │         EXTRACTED TEXT + ACADEMIC DATA          │
           └─────────────────────────────────────────────────┘
                         │                        │
                ┌────────┴────────┐      ┌────────┴────────┐
                ▼                 ▼      ▼                 ▼
    ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
    │  SOP Analyzer    │  │  Resume Analyzer │  │ Academic Scorer  │
    │  ─────────────   │  │  ────────────── │  │ ────────────────  │
    │  🧠 DistilBERT   │  │  📝 NLP Parser   │  │  📊 Normalization │
    │                  │  │                  │  │                   │
    │  • Sentiment     │  │  • Section ID    │  │  • GPA score      │
    │  • Motivation    │  │  • Action verbs  │  │  • Test scores    │
    │  • Goal clarity  │  │  • Impact words  │  │  • English prof.  │
    │  • Confidence    │  │  • Quantify      │  │                   │
    │  • Positivity    │  │  • Tone assess   │  │                   │
    └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘
             │                     │                      │
             └─────────────────────┴──────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │    Score Calculator          │
                    │    ────────────────          │
                    │                              │
                    │  Weighted Combination:       │
                    │  • SOP:        20%          │
                    │  • Resume:     20%          │
                    │  • GPA:        25%          │
                    │  • Tests:      25%          │
                    │  • Visa:       10%          │
                    │                              │
                    │  ┌─────────────────────┐   │
                    │  │ Visa Adjustment     │   │
                    │  │ • USA:     1.0      │   │
                    │  │ • Canada:  1.08     │   │
                    │  │ • Germany: 1.10     │   │
                    │  │ • Singapore: 0.95   │   │
                    │  └─────────────────────┘   │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │   Unified Score (0-100)      │
                    │   ────────────────────       │
                    │                              │
                    │   ≥75: Safe (Green)         │
                    │   60-74: Target (Yellow)    │
                    │   <60: Ambitious (Orange)   │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │    Insight Generator         │
                    │    ─────────────────         │
                    │                              │
                    │  • Strengths                 │
                    │  • Improvements              │
                    │  • SOP feedback              │
                    │  • Resume feedback           │
                    │  • Action plan               │
                    │  • Score explanation         │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              OUTPUT LAYER                                       │
├─────────────────────────────────────────────────────────────────────────────────┤
│                          Structured JSON Response                               │
│                                                                                 │
│  {                                                                              │
│    "unified_score": 78.5,                                                      │
│    "category": "Safe",                                                         │
│    "scores": { "sop": 75, "resume": 82, "academic": 88 },                    │
│    "sop_analysis": { "motivation": 78, "goal_clarity": 73, ... },            │
│    "resume_analysis": { "action_verbs": 15, "quantifications": 12, ... },    │
│    "insights": { "strengths": [...], "improvements": [...], ... },            │
│    "university_probabilities": [...]                                           │
│  }                                                                              │
└─────────────────────────────────────────────────────────────────────────────────┘
"""

MODULE_STRUCTURE = """
╔════════════════════════════════════════════════════════════════════════════════╗
║                          MODULE STRUCTURE                                      ║
╚════════════════════════════════════════════════════════════════════════════════╝

backend/
├── main.py ──────────────────────┐
│   └── FastAPI App               │ Main Entry Point
│                                  │
├── routes/                        │
│   ├── chat.py                    │
│   ├── recommendations.py         │
│   └── admission.py ──────────────┼─── NEW: Admission Analysis Routes
│       ├── POST /analyze          │
│       ├── POST /analyze-text     │
│       ├── GET /health            │
│       └── GET /info              │
│                                  │
├── admission_analysis/ ───────────┼─── NEW: Core Analysis Module
│   ├── __init__.py                │
│   ├── pipeline.py ───────────────┼─── 🎯 Main Orchestrator
│   │   └── AdmissionReadinessPipeline
│   │                              │
│   ├── file_handler.py ───────────┼─── 📤 File Upload & Validation
│   │   └── FileUploadHandler      │
│   │                              │
│   ├── text_extractor.py ─────────┼─── 📄 Text Extraction
│   │   └── TextExtractor          │     (PDF/DOCX/TXT)
│   │                              │
│   ├── sop_analyzer.py ───────────┼─── 🧠 SOP NLP Analysis
│   │   └── SOPAnalyzer            │     (DistilBERT-based)
│   │                              │
│   ├── resume_analyzer.py ────────┼─── 📝 Resume NLP Analysis
│   │   └── ResumeAnalyzer         │     (Pattern Matching + NLP)
│   │                              │
│   ├── score_calculator.py ───────┼─── 📊 Score Calculation
│   │   └── ScoreCalculator        │     (Weighted Combination)
│   │                              │
│   └── insight_generator.py ──────┼─── 💡 Insights & Suggestions
│       └── InsightGenerator       │     (Feedback Generation)
│                                  │
├── chatbot/                       │
│   ├── agent.py                   │ Existing Modules
│   ├── embeddings.py              │
│   ├── knowledge_builder.py       │
│   ├── llm_client.py              │
│   └── rag.py                     │
│                                  │
└── requirements.txt ──────────────┘
    └── Updated with new dependencies:
        • transformers==4.35.0
        • torch==2.1.0
        • PyPDF2==3.0.1
        • python-docx==1.1.0
        • pdfplumber==0.10.3
"""

DATA_FLOW = """
╔════════════════════════════════════════════════════════════════════════════════╗
║                             DATA FLOW                                          ║
╚════════════════════════════════════════════════════════════════════════════════╝

Frontend                API                   Pipeline                    AI/NLP
────────                ───                   ────────                    ──────

  User                   │                        │                          │
   │                     │                        │                          │
   ├─ Upload SOP ───────►│                        │                          │
   ├─ Upload Resume ─────►│                        │                          │
   ├─ Enter GPA ─────────►│                        │                          │
   └─ Enter GRE ─────────►│                        │                          │
                          │                        │                          │
                          │  POST /admission/      │                          │
                          │       analyze          │                          │
                          │                        │                          │
                          ├─ Validate Files ──────►│                          │
                          │                        │                          │
                          │                        ├─ Extract Text ──────────►│
                          │                        │  (PyPDF2/DOCX)          │
                          │                        │                          │
                          │                        ├─ SOP Analysis ──────────►│
                          │                        │                   DistilBERT
                          │                        │                   Sentiment
                          │                        │◄─────────────────────────┤
                          │                        │  Scores (M/G/C/P)        │
                          │                        │                          │
                          │                        ├─ Resume Analysis ───────►│
                          │                        │                   Pattern
                          │                        │                   Matching
                          │                        │◄─────────────────────────┤
                          │                        │  Verbs/Impact/Quant      │
                          │                        │                          │
                          │                        ├─ Calculate Scores        │
                          │                        │  • Text scores           │
                          │                        │  • Academic scores       │
                          │                        │  • Visa adjustment       │
                          │                        │  • Unified score         │
                          │                        │                          │
                          │                        ├─ Generate Insights       │
                          │                        │  • Strengths             │
                          │                        │  • Improvements          │
                          │                        │  • Suggestions           │
                          │                        │                          │
                          │◄─ JSON Response ───────┤                          │
   Response               │  {                     │                          │
   ────────               │    unified_score,      │                          │
   │                      │    category,           │                          │
   ├─ Display Score       │    insights,           │                          │
   ├─ Show Category       │    breakdown,          │                          │
   ├─ List Strengths      │    ...                 │                          │
   ├─ Show Improvements   │  }                     │                          │
   └─ Action Plan         │                        │                          │
                          │                        │                          │
"""

SCORING_BREAKDOWN = """
╔════════════════════════════════════════════════════════════════════════════════╗
║                          SCORING BREAKDOWN                                     ║
╚════════════════════════════════════════════════════════════════════════════════╝

                        UNIFIED ADMISSION SCORE (0-100)
                               ┌──────────┐
                               │   78.5   │
                               └─────┬────┘
                                     │
         ┌───────────┬───────────────┼───────────────┬───────────┐
         │           │               │               │           │
         ▼           ▼               ▼               ▼           ▼
    ┌────────┐  ┌────────┐     ┌────────┐     ┌────────┐  ┌────────┐
    │  SOP   │  │ Resume │     │  GPA   │     │  Tests │  │  Visa  │
    │  20%   │  │  20%   │     │  25%   │     │  25%   │  │  10%   │
    └───┬────┘  └───┬────┘     └───┬────┘     └───┬────┘  └───┬────┘
        │           │              │              │           │
        ▼           ▼              ▼              ▼           ▼
    ┌────────┐  ┌────────┐     ┌────────┐     ┌────────┐  ┌────────┐
    │  75.2  │  │  82.3  │     │  88.5  │     │  88.5  │  │ +2.75  │
    └───┬────┘  └───┬────┘     └───┬────┘     └───┬────┘  └────────┘
        │           │              │              │
        ▼           ▼              ▼              ▼
     15.04       16.46          22.13          22.13         Adjustment
    points      points         points         points

    
SOP Breakdown (75.2)              Resume Breakdown (82.3)
─────────────────                 ────────────────────────
┌─────────────────┐              ┌──────────────────────┐
│ Motivation: 78  │              │ Action Verbs:    15  │
│ Goal Clarity: 73│              │ Impact Words:    8   │
│ Confidence: 75  │              │ Quantifications: 12  │
│ Positivity: 75  │              │ Weak Words:      2   │
└─────────────────┘              └──────────────────────┘
    Average = 75.2                 Weighted = 82.3


Academic Breakdown (88.5)         Visa Adjustment
──────────────────────            ─────────────────
┌─────────────────────┐          ┌──────────────────┐
│ GPA:  3.9/4.0 = 97.5│          │ USA:    1.0 (0%) │
│ GRE:  338/340 = 99.4│          │ Canada: 1.08(+8%)│
│ TOEFL:115/120 = 95.8│          │ Germany:1.10(+10)│
└─────────────────────┘          └──────────────────┘
    Average = 97.6                 Average = +3.5%
    Weighted = 88.5                Applied = +2.75


FINAL CATEGORIZATION
────────────────────
Score: 78.5
 ├── ≥75: ✅ SAFE (High probability: 75-90%)
 ├── 60-74: Target (Good chances: 50-75%)
 └── <60: Ambitious (Reach: 20-50%)

Result: SAFE CATEGORY 🎯
"""

def print_all_diagrams():
    """Print all architecture diagrams"""
    print(PIPELINE_ARCHITECTURE)
    print("\n" + "="*80 + "\n")
    print(MODULE_STRUCTURE)
    print("\n" + "="*80 + "\n")
    print(DATA_FLOW)
    print("\n" + "="*80 + "\n")
    print(SCORING_BREAKDOWN)


if __name__ == "__main__":
    print_all_diagrams()

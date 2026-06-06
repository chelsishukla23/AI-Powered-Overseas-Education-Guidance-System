"""
Admission Analysis API Routes

FastAPI endpoints for admission readiness analysis.

Endpoints:
- POST /admission/analyze: Analyze SOP and Resume for admission readiness
- GET /admission/health: Health check for analysis components
"""

import logging
from typing import Optional, List
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from admission_analysis.pipeline import AdmissionReadinessPipeline, PipelineError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Initialize pipeline (singleton pattern)
_pipeline = None


def get_pipeline() -> AdmissionReadinessPipeline:
    """Get or create pipeline instance."""
    global _pipeline
    if _pipeline is None:
        _pipeline = AdmissionReadinessPipeline()
    return _pipeline


# Request/Response Models
class AdmissionAnalysisRequest(BaseModel):
    """Request model for admission analysis (when using text inputs)"""
    sop_text: Optional[str] = Field(None, description="Statement of Purpose text")
    resume_text: Optional[str] = Field(None, description="Resume/CV text")
    
    # Academic data
    gpa: Optional[float] = Field(None, ge=0, le=5, description="GPA")
    gpa_scale: float = Field(4.0, description="GPA scale (default 4.0)")
    gre_verbal: Optional[int] = Field(None, ge=0, le=170, description="GRE Verbal score")
    gre_quant: Optional[int] = Field(None, ge=0, le=170, description="GRE Quantitative score")
    gre_total: Optional[int] = Field(None, ge=0, le=340, description="GRE Total score")
    toefl: Optional[int] = Field(None, ge=0, le=120, description="TOEFL score")
    ielts: Optional[float] = Field(None, ge=0, le=9, description="IELTS score")
    sat: Optional[int] = Field(None, ge=0, le=1600, description="SAT score")
    
    # Additional data
    target_countries: Optional[List[str]] = Field(
        None, 
        description="List of target countries",
        example=["USA", "Canada", "UK"]
    )
    program_type: str = Field("graduate", description="Program type: graduate or undergraduate")


class AdmissionAnalysisResponse(BaseModel):
    """Response model for admission analysis"""
    success: bool
    error: Optional[str] = None
    data: Optional[dict] = None


# API Endpoints

@router.post("/analyze", response_model=AdmissionAnalysisResponse)
async def analyze_admission_readiness(
    # File uploads
    sop_file: Optional[UploadFile] = File(None, description="SOP file (PDF/DOCX/TXT)"),
    resume_file: Optional[UploadFile] = File(None, description="Resume file (PDF/DOCX/TXT)"),
    
    # Text inputs (as form fields when files not provided)
    sop_text: Optional[str] = Form(None, description="SOP text (if not uploading file)"),
    resume_text: Optional[str] = Form(None, description="Resume text (if not uploading file)"),
    
    # Academic data (as form fields)
    gpa: Optional[float] = Form(None, description="GPA"),
    gpa_scale: float = Form(4.0, description="GPA scale"),
    gre_verbal: Optional[int] = Form(None, description="GRE Verbal score"),
    gre_quant: Optional[int] = Form(None, description="GRE Quantitative score"),
    gre_total: Optional[int] = Form(None, description="GRE Total score"),
    toefl: Optional[int] = Form(None, description="TOEFL score"),
    ielts: Optional[float] = Form(None, description="IELTS score"),
    sat: Optional[int] = Form(None, description="SAT score"),
    
    # Additional data
    target_countries: Optional[str] = Form(None, description="Comma-separated list of countries"),
    program_type: str = Form("graduate", description="Program type: graduate or undergraduate")
):
    """
    Analyze admission readiness based on SOP, Resume, and academic credentials.
    
    Accepts either file uploads or pasted text for SOP and Resume.
    Returns comprehensive analysis with scores, insights, and suggestions.
    
    **Example Usage:**
    
    Upload files:
    ```
    POST /admission/analyze
    Content-Type: multipart/form-data
    
    sop_file: <file>
    resume_file: <file>
    gpa: 3.7
    gre_total: 320
    toefl: 105
    target_countries: "USA,Canada"
    ```
    
    Or paste text:
    ```
    POST /admission/analyze
    Content-Type: multipart/form-data
    
    sop_text: "My passion for computer science..."
    resume_text: "EDUCATION\\nMassachusetts Institute..."
    gpa: 3.7
    ```
    """
    logger.info("📨 Received admission analysis request")
    
    try:
        # Get pipeline
        pipeline = get_pipeline()
        
        # Process file uploads if provided
        sop_file_bytes = None
        sop_filename = None
        resume_file_bytes = None
        resume_filename = None
        
        if sop_file:
            sop_file_bytes = await sop_file.read()
            sop_filename = sop_file.filename
            logger.info(f"📄 SOP file uploaded: {sop_filename}")
        
        if resume_file:
            resume_file_bytes = await resume_file.read()
            resume_filename = resume_file.filename
            logger.info(f"📄 Resume file uploaded: {resume_filename}")
        
        # Parse target countries
        countries_list = None
        if target_countries:
            countries_list = [c.strip() for c in target_countries.split(",") if c.strip()]
        
        # Run pipeline analysis
        result = pipeline.analyze(
            # File inputs
            sop_file=sop_file_bytes,
            sop_filename=sop_filename,
            sop_text=sop_text,
            resume_file=resume_file_bytes,
            resume_filename=resume_filename,
            resume_text=resume_text,
            
            # Academic inputs
            gpa=gpa,
            gpa_scale=gpa_scale,
            gre_verbal=gre_verbal,
            gre_quant=gre_quant,
            gre_total=gre_total,
            toefl=toefl,
            ielts=ielts,
            sat=sat,
            
            # Additional inputs
            target_countries=countries_list,
            program_type=program_type
        )
        
        if result["success"]:
            logger.info(f"✅ Analysis completed successfully - Score: {result['data']['unified_score']:.1f}")
            return AdmissionAnalysisResponse(**result)
        else:
            logger.error(f"❌ Analysis failed: {result['error']}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["error"]
            )
    
    except PipelineError as e:
        logger.error(f"❌ Pipeline error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.post("/analyze-text", response_model=AdmissionAnalysisResponse)
async def analyze_text_only(request: AdmissionAnalysisRequest):
    """
    Analyze admission readiness using text-only inputs (no file uploads).
    
    Useful for API clients that prefer JSON payloads.
    
    **Example:**
    ```json
    {
      "sop_text": "My passion for computer science...",
      "resume_text": "EDUCATION\\nMIT...",
      "gpa": 3.7,
      "gre_total": 320,
      "toefl": 105,
      "target_countries": ["USA", "Canada"]
    }
    ```
    """
    logger.info("📨 Received text-only admission analysis request")
    
    try:
        pipeline = get_pipeline()
        
        result = pipeline.analyze(
            sop_text=request.sop_text,
            resume_text=request.resume_text,
            gpa=request.gpa,
            gpa_scale=request.gpa_scale,
            gre_verbal=request.gre_verbal,
            gre_quant=request.gre_quant,
            gre_total=request.gre_total,
            toefl=request.toefl,
            ielts=request.ielts,
            sat=request.sat,
            target_countries=request.target_countries,
            program_type=request.program_type
        )
        
        if result["success"]:
            logger.info(f"✅ Analysis completed - Score: {result['data']['unified_score']:.1f}")
            return AdmissionAnalysisResponse(**result)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["error"]
            )
    
    except Exception as e:
        logger.error(f"❌ Error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/health")
async def health_check():
    """
    Health check endpoint for admission analysis service.
    
    Returns status of all pipeline components.
    """
    try:
        pipeline = get_pipeline()
        health = pipeline.health_check()
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": "healthy",
                "service": "Admission Readiness Analysis",
                "components": health
            }
        )
    
    except Exception as e:
        logger.error(f"❌ Health check failed: {e}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "error": str(e)
            }
        )


@router.get("/info")
async def get_info():
    """
    Get information about the admission analysis service.
    """
    return {
        "service": "Admission Readiness Analysis",
        "version": "1.0.0",
        "description": "AI-powered SOP and Resume analysis with admission probability estimation",
        "features": [
            "SOP sentiment analysis with motivation, goal clarity, and confidence scoring",
            "Resume analysis with action verb and quantification detection",
            "Academic score integration (GPA, GRE, TOEFL, SAT)",
            "Visa policy adjustments by country",
            "Unified admission readiness score (0-100)",
            "Personalized insights and improvement suggestions",
            "University-specific admission probability estimates"
        ],
        "supported_formats": ["PDF", "DOCX", "TXT"],
        "endpoints": {
            "POST /analyze": "Analyze with file uploads",
            "POST /analyze-text": "Analyze with text-only JSON",
            "GET /health": "Service health check",
            "GET /info": "Service information"
        }
    }

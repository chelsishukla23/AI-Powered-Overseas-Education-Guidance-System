"""
Admission Readiness Pipeline

Main orchestration pipeline that combines all analysis components
to produce comprehensive admission readiness assessment.

Pipeline Flow:
1. File Upload & Validation
2. Text Extraction
3. SOP NLP Analysis
4. Resume NLP Analysis
5. Text Score Generation
6. Academic Score Combination
7. Visa Policy Adjustment
8. Unified Score Calculation
9. Insights & Suggestions Generation
10. Frontend-Ready JSON Output
"""

import logging
from typing import Dict, Optional, List, Tuple
import traceback

from .file_handler import FileUploadHandler, FileValidationError
from .text_extractor import TextExtractor, TextExtractionError
from .sop_analyzer import SOPAnalyzer
from .resume_analyzer import ResumeAnalyzer
from .score_calculator import ScoreCalculator
from .insight_generator import InsightGenerator

logger = logging.getLogger(__name__)


class PipelineError(Exception):
    """Custom exception for pipeline errors"""
    pass


class AdmissionReadinessPipeline:
    """
    End-to-end pipeline for admission readiness analysis.
    
    Orchestrates the complete workflow from file upload to insights generation.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize pipeline with all components.
        
        Args:
            config: Optional configuration dictionary
        """
        logger.info("🚀 Initializing Admission Readiness Pipeline...")
        
        try:
            self.file_handler = FileUploadHandler()
            self.text_extractor = TextExtractor()
            self.sop_analyzer = SOPAnalyzer(use_transformers=True)
            self.resume_analyzer = ResumeAnalyzer()
            self.score_calculator = ScoreCalculator(config=config)
            self.insight_generator = InsightGenerator()
            
            logger.info("✅ Pipeline initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Pipeline initialization failed: {e}")
            raise PipelineError(f"Failed to initialize pipeline: {str(e)}")
    
    def analyze(
        self,
        # File inputs
        sop_file: Optional[bytes] = None,
        sop_filename: Optional[str] = None,
        sop_text: Optional[str] = None,
        resume_file: Optional[bytes] = None,
        resume_filename: Optional[str] = None,
        resume_text: Optional[str] = None,
        
        # Academic inputs
        gpa: Optional[float] = None,
        gpa_scale: float = 4.0,
        gre_verbal: Optional[int] = None,
        gre_quant: Optional[int] = None,
        gre_total: Optional[int] = None,
        toefl: Optional[int] = None,
        ielts: Optional[float] = None,
        sat: Optional[int] = None,
        
        # Additional inputs
        target_countries: Optional[List[str]] = None,
        universities: Optional[List[Dict]] = None,
        program_type: str = "graduate",
        custom_weights: Optional[Dict] = None
        
    ) -> Dict:
        """
        Run complete admission readiness analysis pipeline.
        
        Args:
            sop_file: SOP file bytes (optional)
            sop_filename: SOP filename (optional)
            sop_text: Pasted SOP text (optional)
            resume_file: Resume file bytes (optional)
            resume_filename: Resume filename (optional)
            resume_text: Pasted resume text (optional)
            gpa: Grade Point Average
            gpa_scale: GPA scale (default 4.0)
            gre_verbal: GRE Verbal score
            gre_quant: GRE Quantitative score
            gre_total: GRE Total score
            toefl: TOEFL score
            ielts: IELTS score
            sat: SAT score
            target_countries: List of target countries
            universities: List of universities for probability calculation
            program_type: "graduate" or "undergraduate"
            custom_weights: Optional custom weights for scoring
        
        Returns:
            Comprehensive analysis results as JSON-ready dictionary
            
        Raises:
            PipelineError: If any step fails
        """
        logger.info("=" * 80)
        logger.info("🎓 STARTING ADMISSION READINESS ANALYSIS")
        logger.info("=" * 80)
        
        result = {
            "success": False,
            "error": None,
            "data": None
        }
        
        try:
            # Step 1: File Upload & Validation
            logger.info("\n📤 STEP 1: File Upload & Validation")
            validation_result = self._step_1_validate_files(
                sop_file, sop_filename, sop_text,
                resume_file, resume_filename, resume_text
            )
            
            # Step 2: Text Extraction
            logger.info("\n📄 STEP 2: Text Extraction")
            extraction_result = self._step_2_extract_text(validation_result)
            
            # Step 3: SOP NLP Analysis
            logger.info("\n🧠 STEP 3: SOP NLP Analysis")
            sop_analysis = self._step_3_analyze_sop(extraction_result["sop_text"])
            
            # Step 4: Resume NLP Analysis
            logger.info("\n📝 STEP 4: Resume NLP Analysis")
            resume_analysis = self._step_4_analyze_resume(extraction_result["resume_text"])
            
            # Step 5: Text Score Generation
            logger.info("\n📊 STEP 5: Text Score Generation")
            text_scores = self._step_5_calculate_text_scores(sop_analysis, resume_analysis)
            
            # Step 6: Academic Score Calculation
            logger.info("\n🎯 STEP 6: Academic Score Calculation")
            academic_scores = self._step_6_calculate_academic_scores(
                gpa, gpa_scale, gre_verbal, gre_quant, gre_total,
                toefl, ielts, sat, program_type
            )
            
            # Step 7-9: Unified Score with Visa Adjustment
            logger.info("\n🏆 STEP 7-9: Unified Score Calculation")
            unified_result = self._step_7_9_calculate_unified_score(
                text_scores, academic_scores, target_countries, custom_weights
            )
            
            # Step 10: Insights & Suggestions
            logger.info("\n💡 STEP 10: Insights & Suggestions Generation")
            insights = self._step_10_generate_insights(
                sop_analysis, resume_analysis, text_scores,
                unified_result, academic_scores
            )
            
            # Generate university probabilities if provided
            university_probabilities = []
            if universities:
                logger.info("\n🎓 Calculating University Probabilities")
                university_probabilities = self.score_calculator.generate_university_probabilities(
                    unified_result["unified_score"],
                    universities
                )
            
            # Compile final result
            result["success"] = True
            result["data"] = {
                "unified_score": unified_result["unified_score"],
                "category": unified_result["category"],
                "category_description": unified_result["category_description"],
                
                "scores": {
                    "sop": text_scores["sop_score"],
                    "resume": text_scores["resume_score"],
                    "academic": academic_scores.get("overall_academic_score", 0),
                    "text_combined": text_scores["combined_text_score"]
                },
                
                "score_breakdown": unified_result["breakdown"],
                
                "sop_analysis": {
                    "motivation": sop_analysis["motivation_score"],
                    "goal_clarity": sop_analysis["goal_clarity_score"],
                    "confidence": sop_analysis["confidence_score"],
                    "positivity": sop_analysis["positivity_score"],
                    "overall_tone": sop_analysis["overall_tone"],
                    "sentence_count": sop_analysis["sentence_count"],
                    "strong_sentences": sop_analysis["strong_sentences"],
                    "weak_sentences": sop_analysis["weak_sentences"]
                },
                
                "resume_analysis": {
                    "overall_score": resume_analysis["overall_score"],
                    "action_verbs": resume_analysis["action_verb_count"],
                    "impact_words": resume_analysis["impact_word_count"],
                    "quantifications": resume_analysis["quantification_count"],
                    "tone": resume_analysis["tone_assessment"],
                    "strong_points": resume_analysis["strong_points"],
                    "improvement_areas": resume_analysis["improvement_areas"]
                },
                
                "insights": insights,
                
                "university_probabilities": university_probabilities,
                
                "visa_adjustment": unified_result.get("visa_details", {}),
                
                "metadata": {
                    "program_type": program_type,
                    "target_countries": target_countries or [],
                    "analysis_version": "1.0.0"
                },
                
                "disclaimer": (
                    "This analysis provides guidance only and does not guarantee admission. "
                    "Actual admission decisions depend on many factors including program-specific "
                    "requirements, competition, and institutional priorities."
                )
            }
            
            logger.info("\n" + "=" * 80)
            logger.info(f"✅ ANALYSIS COMPLETE - Unified Score: {unified_result['unified_score']:.1f}/100")
            logger.info(f"📊 Category: {unified_result['category']} - {unified_result['category_description']}")
            logger.info("=" * 80 + "\n")
            
        except Exception as e:
            logger.error(f"\n❌ PIPELINE ERROR: {e}")
            logger.error(traceback.format_exc())
            result["success"] = False
            result["error"] = str(e)
            result["error_type"] = type(e).__name__
        
        return result
    
    def _step_1_validate_files(
        self, 
        sop_file, sop_filename, sop_text,
        resume_file, resume_filename, resume_text
    ) -> Dict:
        """Step 1: Validate uploaded files."""
        validation_result = self.file_handler.process_upload(
            sop_file=sop_file,
            sop_filename=sop_filename,
            sop_text=sop_text,
            resume_file=resume_file,
            resume_filename=resume_filename,
            resume_text=resume_text
        )
        
        # Check if at least one input is valid
        if not validation_result["sop"]["valid"] and not validation_result["resume"]["valid"]:
            raise PipelineError(
                f"Both SOP and Resume validation failed. "
                f"SOP Error: {validation_result['sop']['error']}. "
                f"Resume Error: {validation_result['resume']['error']}"
            )
        
        return validation_result
    
    def _step_2_extract_text(self, validation_result: Dict) -> Dict:
        """Step 2: Extract text from files."""
        extraction_result = self.text_extractor.process_documents(validation_result)
        
        # Check if we have at least one text
        if not extraction_result["sop_text"] and not extraction_result["resume_text"]:
            raise PipelineError(
                f"Text extraction failed for both documents. "
                f"SOP: {extraction_result['sop_error']}. "
                f"Resume: {extraction_result['resume_error']}"
            )
        
        return extraction_result
    
    def _step_3_analyze_sop(self, sop_text: Optional[str]) -> Dict:
        """Step 3: Analyze SOP with NLP."""
        if not sop_text:
            logger.warning("⚠️ No SOP text available, returning empty analysis")
            return self.sop_analyzer._empty_analysis()
        
        return self.sop_analyzer.analyze_sop(sop_text)
    
    def _step_4_analyze_resume(self, resume_text: Optional[str]) -> Dict:
        """Step 4: Analyze Resume with NLP."""
        if not resume_text:
            logger.warning("⚠️ No Resume text available, returning minimal analysis")
            return {
                "overall_score": 0,
                "action_verb_count": 0,
                "impact_word_count": 0,
                "quantification_count": 0,
                "weak_word_count": 0,
                "tone_assessment": "No resume provided",
                "strong_points": [],
                "improvement_areas": ["Resume not provided"],
                "sections": {},
                "word_count": 0
            }
        
        return self.resume_analyzer.analyze_resume(resume_text)
    
    def _step_5_calculate_text_scores(
        self, 
        sop_analysis: Dict, 
        resume_analysis: Dict
    ) -> Dict:
        """Step 5: Calculate text scores."""
        return self.score_calculator.calculate_text_scores(
            sop_analysis, resume_analysis
        )
    
    def _step_6_calculate_academic_scores(
        self,
        gpa, gpa_scale, gre_verbal, gre_quant, gre_total,
        toefl, ielts, sat, program_type
    ) -> Dict:
        """Step 6: Calculate academic scores."""
        return self.score_calculator.calculate_academic_score(
            gpa=gpa,
            gpa_scale=gpa_scale,
            gre_verbal=gre_verbal,
            gre_quant=gre_quant,
            gre_total=gre_total,
            toefl=toefl,
            ielts=ielts,
            sat=sat,
            program_type=program_type
        )
    
    def _step_7_9_calculate_unified_score(
        self,
        text_scores: Dict,
        academic_scores: Dict,
        target_countries: Optional[List[str]],
        custom_weights: Optional[Dict]
    ) -> Dict:
        """Steps 7-9: Calculate unified score with visa adjustment."""
        return self.score_calculator.calculate_unified_score(
            text_scores=text_scores,
            academic_scores=academic_scores,
            target_countries=target_countries,
            custom_weights=custom_weights
        )
    
    def _step_10_generate_insights(
        self,
        sop_analysis: Dict,
        resume_analysis: Dict,
        text_scores: Dict,
        unified_result: Dict,
        academic_scores: Dict
    ) -> Dict:
        """Step 10: Generate insights and suggestions."""
        return self.insight_generator.generate_insights(
            sop_analysis=sop_analysis,
            resume_analysis=resume_analysis,
            text_scores=text_scores,
            unified_result=unified_result,
            academic_scores=academic_scores
        )
    
    def health_check(self) -> Dict:
        """
        Check health of all pipeline components.
        
        Returns:
            Dictionary with component status
        """
        health = {
            "pipeline": "healthy",
            "components": {}
        }
        
        try:
            health["components"]["file_handler"] = "ok"
            health["components"]["text_extractor"] = "ok" if self.text_extractor._pdf_available else "limited"
            health["components"]["sop_analyzer"] = "ok" if self.sop_analyzer.use_transformers else "fallback"
            health["components"]["resume_analyzer"] = "ok"
            health["components"]["score_calculator"] = "ok"
            health["components"]["insight_generator"] = "ok"
        except Exception as e:
            health["pipeline"] = "degraded"
            health["error"] = str(e)
        
        return health

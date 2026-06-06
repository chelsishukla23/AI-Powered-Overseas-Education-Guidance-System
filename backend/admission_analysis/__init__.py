"""
Admission Readiness Analysis Module

A comprehensive system for analyzing Statement of Purpose (SOP) and Resume documents
to provide admission readiness scores and personalized insights.

Components:
- file_handler: Document upload and validation
- text_extractor: Extract text from PDF/DOCX/TXT files
- sop_analyzer: NLP-based SOP analysis with sentiment scoring
- resume_analyzer: Resume section analysis and scoring
- score_calculator: Unified score calculation with academic integration
- insight_generator: Personalized feedback and suggestions
"""

from .pipeline import AdmissionReadinessPipeline

__all__ = ['AdmissionReadinessPipeline']

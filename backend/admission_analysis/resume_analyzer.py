"""
Resume NLP Analyzer

Performs comprehensive analysis on Resume documents.

Features:
- Section segmentation (Skills, Experience, Projects, Education)
- Tone analysis (professional, neutral, vague)
- Action verb detection
- Impact word identification
- Quantification detection
- Section-wise sentiment scoring
"""

import logging
from typing import List, Dict, Optional
import re

logger = logging.getLogger(__name__)


class ResumeAnalyzer:
    """
    Analyzes Resume documents using NLP and pattern matching.
    
    Provides:
    - Section segmentation and identification
    - Professional tone assessment
    - Action verb and impact word detection
    - Quantification analysis
    - Section-wise scoring
    """
    
    def __init__(self):
        """Initialize resume analyzer with patterns and keywords."""
        self._init_patterns()
        self._init_keywords()
    
    def _init_patterns(self):
        """Initialize regex patterns for resume parsing."""
        
        # Section headers (case-insensitive)
        self.section_patterns = {
            'education': r'\b(education|academic|qualification|degree)\b',
            'experience': r'\b(experience|employment|work history|professional)\b',
            'skills': r'\b(skills|technical skills|competencies|expertise|proficiencies)\b',
            'projects': r'\b(projects|portfolio|research|publications)\b',
            'achievements': r'\b(achievements|awards|honors|accomplishments)\b',
            'certifications': r'\b(certifications|certificates|licenses)\b',
            'summary': r'\b(summary|profile|objective|about)\b'
        }
        
        # Quantification patterns
        self.quantification_patterns = [
            r'\d+%',  # Percentages
            r'\$\d+[KMB]?',  # Money
            r'\d+\+?\s*(million|thousand|hundred|billion)',  # Large numbers
            r'\d+\s*(users|customers|clients|projects|people)',  # Counts
            r'\b\d{1,3}(,\d{3})*\b',  # Numbers with commas
            r'increased.*?by.*?\d+',  # Increase statements
            r'reduced.*?by.*?\d+',  # Reduction statements
            r'achieved.*?\d+',  # Achievement numbers
        ]
        
        # Date patterns
        self.date_pattern = r'\b(20\d{2}|19\d{2})\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d{4}\b'
    
    def _init_keywords(self):
        """Initialize keyword lists for analysis."""
        
        # Strong action verbs
        self.action_verbs = [
            # Leadership
            'led', 'managed', 'directed', 'supervised', 'coordinated',
            'orchestrated', 'spearheaded', 'pioneered', 'initiated',
            
            # Achievement
            'achieved', 'accomplished', 'delivered', 'completed',
            'exceeded', 'outperformed', 'surpassed',
            
            # Creation/Innovation
            'developed', 'created', 'designed', 'built', 'implemented',
            'established', 'launched', 'introduced', 'engineered',
            'architected', 'innovated', 'invented',
            
            # Improvement
            'improved', 'enhanced', 'optimized', 'streamlined',
            'refined', 'upgraded', 'modernized', 'transformed',
            
            # Analysis
            'analyzed', 'evaluated', 'assessed', 'researched',
            'investigated', 'examined', 'studied',
            
            # Collaboration
            'collaborated', 'partnered', 'cooperated', 'contributed',
            'participated', 'engaged',
            
            # Problem-solving
            'solved', 'resolved', 'addressed', 'mitigated',
            'troubleshot', 'debugged', 'fixed'
        ]
        
        # Impact words
        self.impact_words = [
            'significant', 'substantial', 'major', 'critical', 'key',
            'strategic', 'innovative', 'successful', 'effective',
            'efficient', 'scalable', 'robust', 'comprehensive',
            'advanced', 'cutting-edge', 'state-of-the-art'
        ]
        
        # Technical/Professional indicators
        self.professional_indicators = [
            'proficient', 'experienced', 'skilled', 'expert',
            'advanced', 'intermediate', 'certified', 'specialized'
        ]
        
        # Vague/weak words to flag
        self.weak_words = [
            'responsible for', 'duties included', 'helped', 'assisted',
            'involved in', 'participated in', 'worked on', 'familiar with',
            'some', 'basic', 'beginner', 'learning'
        ]
    
    def analyze_resume(self, resume_text: str) -> Dict:
        """
        Perform comprehensive resume analysis.
        
        Args:
            resume_text: Raw resume text
        
        Returns:
            Dictionary containing:
            - sections: Identified sections with content
            - section_scores: Score for each section
            - action_verb_count: Number of strong action verbs
            - impact_word_count: Number of impact words
            - quantification_count: Number of quantifications
            - tone_assessment: Professional, neutral, or vague
            - strong_points: Highlighted strong elements
            - improvement_areas: Areas needing improvement
            - overall_score: 0-100
        """
        logger.info("🔍 Analyzing Resume...")
        
        # Segment resume into sections
        sections = self._segment_sections(resume_text)
        
        if not sections:
            logger.warning("⚠️ No clear sections found in resume")
            sections = {'general': resume_text}
        
        logger.info(f"📝 Found sections: {list(sections.keys())}")
        
        # Analyze each section
        section_analysis = self._analyze_sections(sections)
        
        # Count action verbs
        action_verb_count = self._count_action_verbs(resume_text)
        
        # Count impact words
        impact_word_count = self._count_impact_words(resume_text)
        
        # Count quantifications
        quantification_count = self._count_quantifications(resume_text)
        
        # Detect weak words
        weak_word_count = self._count_weak_words(resume_text)
        
        # Assess tone
        tone_assessment = self._assess_tone(
            action_verb_count, impact_word_count, 
            quantification_count, weak_word_count, resume_text
        )
        
        # Identify strong points
        strong_points = self._identify_strong_points(
            section_analysis, action_verb_count, 
            impact_word_count, quantification_count
        )
        
        # Identify improvement areas
        improvement_areas = self._identify_improvement_areas(
            section_analysis, weak_word_count, quantification_count
        )
        
        # Calculate overall score
        overall_score = self._calculate_overall_score(
            section_analysis, action_verb_count, 
            impact_word_count, quantification_count, weak_word_count
        )
        
        result = {
            "sections": section_analysis,
            "action_verb_count": action_verb_count,
            "impact_word_count": impact_word_count,
            "quantification_count": quantification_count,
            "weak_word_count": weak_word_count,
            "tone_assessment": tone_assessment,
            "strong_points": strong_points,
            "improvement_areas": improvement_areas,
            "overall_score": round(overall_score, 2),
            "word_count": len(resume_text.split())
        }
        
        logger.info(f"✅ Resume analysis complete - Score: {overall_score:.1f}")
        
        return result
    
    def _segment_sections(self, text: str) -> Dict[str, str]:
        """
        Segment resume into sections.
        
        Args:
            text: Raw resume text
        
        Returns:
            Dictionary of section name -> section content
        """
        sections = {}
        lines = text.split('\n')
        
        current_section = 'general'
        current_content = []
        
        for line in lines:
            line_lower = line.lower().strip()
            
            # Check if line is a section header
            section_found = None
            for section_name, pattern in self.section_patterns.items():
                if re.search(pattern, line_lower, re.IGNORECASE):
                    section_found = section_name
                    break
            
            if section_found:
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                
                # Start new section
                current_section = section_found
                current_content = []
            else:
                current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def _analyze_sections(self, sections: Dict[str, str]) -> Dict[str, Dict]:
        """
        Analyze each section individually.
        
        Args:
            sections: Dictionary of sections
        
        Returns:
            Dictionary of section analysis
        """
        analysis = {}
        
        for section_name, content in sections.items():
            analysis[section_name] = {
                "content_length": len(content),
                "word_count": len(content.split()),
                "action_verbs": self._count_action_verbs(content),
                "impact_words": self._count_impact_words(content),
                "quantifications": self._count_quantifications(content),
                "weak_words": self._count_weak_words(content),
                "score": self._score_section(content, section_name)
            }
        
        return analysis
    
    def _count_action_verbs(self, text: str) -> int:
        """Count strong action verbs in text."""
        text_lower = text.lower()
        count = sum(1 for verb in self.action_verbs if re.search(r'\b' + verb + r'\b', text_lower))
        return count
    
    def _count_impact_words(self, text: str) -> int:
        """Count impact words in text."""
        text_lower = text.lower()
        count = sum(1 for word in self.impact_words if re.search(r'\b' + word + r'\b', text_lower))
        return count
    
    def _count_quantifications(self, text: str) -> int:
        """Count quantifications in text."""
        count = 0
        for pattern in self.quantification_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            count += len(matches)
        return count
    
    def _count_weak_words(self, text: str) -> int:
        """Count weak/vague words in text."""
        text_lower = text.lower()
        count = sum(1 for word in self.weak_words if word in text_lower)
        return count
    
    def _score_section(self, content: str, section_name: str) -> float:
        """
        Score individual section.
        
        Args:
            content: Section content
            section_name: Name of section
        
        Returns:
            Section score (0-100)
        """
        if not content or len(content.strip()) < 20:
            return 0.0
        
        # Base score
        score = 50.0
        
        # Action verbs boost
        action_count = self._count_action_verbs(content)
        score += min(20, action_count * 2)
        
        # Impact words boost
        impact_count = self._count_impact_words(content)
        score += min(15, impact_count * 3)
        
        # Quantification boost
        quant_count = self._count_quantifications(content)
        score += min(15, quant_count * 5)
        
        # Weak words penalty
        weak_count = self._count_weak_words(content)
        score -= min(20, weak_count * 4)
        
        # Section-specific adjustments
        if section_name == 'experience' and action_count < 2:
            score -= 10
        
        if section_name == 'skills' and len(content.split()) < 10:
            score -= 15
        
        return max(0, min(100, score))
    
    def _assess_tone(
        self, 
        action_verbs: int, 
        impact_words: int, 
        quantifications: int, 
        weak_words: int,
        text: str
    ) -> str:
        """
        Assess overall tone of resume.
        
        Returns:
            Tone description
        """
        word_count = len(text.split())
        
        # Calculate ratios
        action_ratio = (action_verbs / word_count) * 100 if word_count > 0 else 0
        impact_ratio = (impact_words / word_count) * 100 if word_count > 0 else 0
        weak_ratio = (weak_words / word_count) * 100 if word_count > 0 else 0
        
        if action_ratio > 3 and impact_ratio > 2 and weak_ratio < 1:
            return "Professional: Strong action-oriented language with impact"
        elif action_ratio > 2 and impact_ratio > 1:
            return "Good: Mostly professional with room for improvement"
        elif weak_ratio > 2:
            return "Vague: Contains too many weak or passive phrases"
        else:
            return "Neutral: Standard professional language"
    
    def _identify_strong_points(
        self, 
        section_analysis: Dict,
        action_verbs: int,
        impact_words: int,
        quantifications: int
    ) -> List[str]:
        """Identify strong points in resume."""
        strong_points = []
        
        if action_verbs > 10:
            strong_points.append(f"Excellent use of action verbs ({action_verbs} found)")
        
        if impact_words > 5:
            strong_points.append(f"Strong impact language ({impact_words} impactful words)")
        
        if quantifications > 5:
            strong_points.append(f"Well-quantified achievements ({quantifications} metrics)")
        
        # Check section scores
        for section, analysis in section_analysis.items():
            if analysis['score'] >= 80:
                strong_points.append(f"Excellent {section} section (Score: {analysis['score']:.0f})")
        
        return strong_points[:5]
    
    def _identify_improvement_areas(
        self,
        section_analysis: Dict,
        weak_words: int,
        quantifications: int
    ) -> List[str]:
        """Identify areas needing improvement."""
        improvements = []
        
        if weak_words > 5:
            improvements.append(f"Reduce weak/passive language ({weak_words} instances found)")
        
        if quantifications < 3:
            improvements.append("Add more quantifiable achievements (numbers, percentages, metrics)")
        
        # Check for missing key sections
        expected_sections = ['experience', 'skills', 'education']
        missing = [s for s in expected_sections if s not in section_analysis]
        if missing:
            improvements.append(f"Consider adding sections: {', '.join(missing)}")
        
        # Check low-scoring sections
        for section, analysis in section_analysis.items():
            if analysis['score'] < 50:
                improvements.append(f"Strengthen {section} section (Current score: {analysis['score']:.0f})")
        
        return improvements[:5]
    
    def _calculate_overall_score(
        self,
        section_analysis: Dict,
        action_verbs: int,
        impact_words: int,
        quantifications: int,
        weak_words: int
    ) -> float:
        """
        Calculate overall resume score.
        
        Returns:
            Score (0-100)
        """
        # Average section scores (60% weight)
        if section_analysis:
            section_scores = [s['score'] for s in section_analysis.values()]
            avg_section_score = sum(section_scores) / len(section_scores)
        else:
            avg_section_score = 0
        
        # Component scores (40% weight)
        action_score = min(100, action_verbs * 5)
        impact_score = min(100, impact_words * 10)
        quant_score = min(100, quantifications * 10)
        weak_penalty = min(50, weak_words * 5)
        
        component_score = (action_score * 0.3 + impact_score * 0.3 + quant_score * 0.4) - weak_penalty
        component_score = max(0, component_score)
        
        # Final weighted score
        overall = (avg_section_score * 0.6) + (component_score * 0.4)
        
        return max(0, min(100, overall))

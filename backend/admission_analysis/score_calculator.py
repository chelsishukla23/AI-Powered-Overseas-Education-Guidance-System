"""
Score Calculator

Calculates normalized scores and combines text analysis with academic metrics.

Features:
- Text score generation (SOP + Resume)
- Academic score combination (GPA, GRE, TOEFL/IELTS)
- Visa policy adjustments
- Unified admission readiness score
- Score categorization (Safe/Target/Ambitious)
"""

import logging
from typing import Dict, Optional, List
import math

logger = logging.getLogger(__name__)


class ScoreCalculator:
    """
    Calculates comprehensive admission readiness scores.
    
    Combines:
    - SOP analysis scores
    - Resume analysis scores
    - Academic metrics (GPA, test scores)
    - Visa policy factors
    - Program requirements
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize score calculator with configuration.
        
        Args:
            config: Configuration dictionary with weights and thresholds
        """
        self.config = config or self._default_config()
    
    def _default_config(self) -> Dict:
        """Return default configuration for score calculation."""
        return {
            # Weights for unified score (must sum to 1.0)
            "weights": {
                "sop": 0.20,           # 20% - Statement of Purpose
                "resume": 0.20,        # 20% - Resume/CV
                "gpa": 0.25,           # 25% - Academic Performance
                "test_scores": 0.25,   # 25% - GRE/SAT/TOEFL
                "visa_adjustment": 0.10  # 10% - Country-specific factors
            },
            
            # Thresholds for categorization
            "thresholds": {
                "safe": 75,        # >= 90: Safe admits
                "target": 60,      # 80-89: Target schools
                "ambitious": 0     # < 80: Ambitious/reach
            },
            
            # Score normalization ranges
            "normalization": {
                "gpa_max": 4.0,
                "gre_max": 340,
                "toefl_max": 120,
                "ielts_max": 9.0,
                "sat_max": 1600
            },
            
            # Visa policy adjustment factors by country
            "visa_factors": {
                "USA": 1.00,
                "UK": 1.05,
                "Canada": 1.08,
                "Australia": 1.03,
                "Germany": 1.10,
                "France": 1.05,
                "Netherlands": 1.07,
                "Singapore": 0.95,
                "Switzerland": 0.90,
                "Ireland": 1.02,
                "New Zealand": 1.04,
                "Sweden": 1.06,
                "Norway": 1.04,
                "Denmark": 1.03,
                "Italy": 0.98,
                "Spain": 0.99,
                "Belgium": 1.01,
                "Austria": 1.00,
                "Japan": 0.92,
                "South Korea": 0.93,
                "China": 0.88,
                "United Arab Emirates": 0.96,
                "Czech Republic": 1.00,
                "Poland": 1.02,
                "Portugal": 0.97,
                "default": 1.00
            }
        }
    
    def calculate_text_scores(
        self, 
        sop_analysis: Dict, 
        resume_analysis: Dict
    ) -> Dict:
        """
        Generate normalized text scores from SOP and Resume analysis.
        
        Args:
            sop_analysis: Results from SOPAnalyzer
            resume_analysis: Results from ResumeAnalyzer
        
        Returns:
            Dictionary with normalized scores and subscores
        """
        logger.info("📊 Calculating text scores...")
        
        # SOP Score (average of component scores)
        sop_components = {
            "motivation": sop_analysis.get("motivation_score", 0),
            "goal_clarity": sop_analysis.get("goal_clarity_score", 0),
            "confidence": sop_analysis.get("confidence_score", 0),
            "positivity": sop_analysis.get("positivity_score", 0)
        }
        sop_score = sum(sop_components.values()) / len(sop_components)
        
        # Resume Score (overall score from analyzer)
        resume_score = resume_analysis.get("overall_score", 0)
        
        result = {
            "sop_score": round(sop_score, 2),
            "sop_components": {k: round(v, 2) for k, v in sop_components.items()},
            "resume_score": round(resume_score, 2),
            "resume_components": {
                "action_verbs": resume_analysis.get("action_verb_count", 0),
                "impact_words": resume_analysis.get("impact_word_count", 0),
                "quantifications": resume_analysis.get("quantification_count", 0)
            },
            "combined_text_score": round((sop_score + resume_score) / 2, 2)
        }
        
        logger.info(f"✅ Text scores - SOP: {sop_score:.1f}, Resume: {resume_score:.1f}")
        
        return result
    
    def calculate_academic_score(
        self,
        gpa: Optional[float] = None,
        gpa_scale: float = 4.0,
        gre_verbal: Optional[int] = None,
        gre_quant: Optional[int] = None,
        gre_total: Optional[int] = None,
        toefl: Optional[int] = None,
        ielts: Optional[float] = None,
        sat: Optional[int] = None,
        program_type: str = "graduate"
    ) -> Dict:
        """
        Calculate normalized academic score.
        
        Args:
            gpa: Grade Point Average
            gpa_scale: GPA scale (default 4.0)
            gre_verbal: GRE Verbal score
            gre_quant: GRE Quantitative score
            gre_total: GRE Total score (alternative to V+Q)
            toefl: TOEFL score
            ielts: IELTS score
            sat: SAT score (for undergraduate)
            program_type: "graduate" or "undergraduate"
        
        Returns:
            Dictionary with normalized academic scores
        """
        logger.info("📚 Calculating academic scores...")
        
        scores = {}
        
        # Normalize GPA to 0-100 scale
        if gpa is not None:
            normalized_gpa = (gpa / gpa_scale) * 100
            scores["gpa_score"] = min(100, max(0, normalized_gpa))
        else:
            scores["gpa_score"] = None
        
        # Normalize test scores based on program type
        if program_type == "graduate":
            # GRE Score
            if gre_total:
                gre_normalized = (gre_total / self.config["normalization"]["gre_max"]) * 100
                scores["gre_score"] = min(100, max(0, gre_normalized))
            elif gre_verbal is not None and gre_quant is not None:
                gre_total_calc = gre_verbal + gre_quant
                gre_normalized = (gre_total_calc / self.config["normalization"]["gre_max"]) * 100
                scores["gre_score"] = min(100, max(0, gre_normalized))
            else:
                scores["gre_score"] = None
            
            # TOEFL/IELTS Score
            if toefl is not None:
                toefl_normalized = (toefl / self.config["normalization"]["toefl_max"]) * 100
                scores["english_score"] = min(100, max(0, toefl_normalized))
            elif ielts is not None:
                ielts_normalized = (ielts / self.config["normalization"]["ielts_max"]) * 100
                scores["english_score"] = min(100, max(0, ielts_normalized))
            else:
                scores["english_score"] = None
            
        else:  # Undergraduate
            # SAT Score
            if sat is not None:
                sat_normalized = (sat / self.config["normalization"]["sat_max"]) * 100
                scores["sat_score"] = min(100, max(0, sat_normalized))
            else:
                scores["sat_score"] = None
            
            # English proficiency still relevant
            if toefl is not None:
                toefl_normalized = (toefl / self.config["normalization"]["toefl_max"]) * 100
                scores["english_score"] = min(100, max(0, toefl_normalized))
            elif ielts is not None:
                ielts_normalized = (ielts / self.config["normalization"]["ielts_max"]) * 100
                scores["english_score"] = min(100, max(0, ielts_normalized))
            else:
                scores["english_score"] = None
        
        # Calculate overall academic score (weighted average of available scores)
        available_scores = [v for v in scores.values() if v is not None]
        if available_scores:
            scores["overall_academic_score"] = round(sum(available_scores) / len(available_scores), 2)
        else:
            scores["overall_academic_score"] = 0
        
        # Round all scores
        scores = {k: round(v, 2) if v is not None else None for k, v in scores.items()}
        
        logger.info(f"✅ Academic score calculated: {scores['overall_academic_score']}")
        
        return scores
    
    def apply_visa_adjustment(
        self,
        base_score: float,
        target_countries: Optional[List[str]] = None
    ) -> Dict:
        """
        Apply visa policy adjustment to score.
        
        Args:
            base_score: Base admission score before adjustment
            target_countries: List of target countries
        
        Returns:
            Dictionary with adjusted scores per country
        """
        if not target_countries:
            return {
                "adjusted_score": base_score,
                "adjustment_factor": 1.0,
                "countries": []
            }
        
        adjustments = {}
        
        for country in target_countries:
            factor = self.config["visa_factors"].get(country, self.config["visa_factors"]["default"])
            adjusted = base_score * factor
            adjusted = min(100, max(0, adjusted))
            
            adjustments[country] = {
                "factor": factor,
                "adjusted_score": round(adjusted, 2),
                "change": round(adjusted - base_score, 2)
            }
        
        # Use average adjustment if multiple countries
        avg_factor = sum(a["factor"] for a in adjustments.values()) / len(adjustments)
        avg_adjusted = sum(a["adjusted_score"] for a in adjustments.values()) / len(adjustments)
        
        return {
            "base_score": round(base_score, 2),
            "adjusted_score": round(avg_adjusted, 2),
            "average_factor": round(avg_factor, 3),
            "countries": adjustments
        }
    
    def calculate_unified_score(
        self,
        text_scores: Dict,
        academic_scores: Dict,
        target_countries: Optional[List[str]] = None,
        custom_weights: Optional[Dict] = None
    ) -> Dict:
        """
        Calculate final unified admission readiness score.
        
        Args:
            text_scores: Output from calculate_text_scores()
            academic_scores: Output from calculate_academic_score()
            target_countries: List of target countries for visa adjustment
            custom_weights: Optional custom weights (overrides config)
        
        Returns:
            Dictionary with unified score and breakdown
        """
        logger.info("🎯 Calculating unified admission readiness score...")
        
        weights = custom_weights or self.config["weights"]
        
        # Extract component scores
        sop_score = text_scores.get("sop_score", 0)
        resume_score = text_scores.get("resume_score", 0)
        academic_score = academic_scores.get("overall_academic_score", 0)
        
        # Calculate weighted base score (before visa adjustment)
        base_score = (
            sop_score * weights["sop"] +
            resume_score * weights["resume"] +
            academic_score * weights["gpa"] +
            academic_score * weights["test_scores"]
        ) / (weights["sop"] + weights["resume"] + weights["gpa"] + weights["test_scores"])
        
        # Apply visa adjustment
        visa_result = self.apply_visa_adjustment(base_score, target_countries)
        
        # Final unified score
        unified_score = visa_result["adjusted_score"]
        
        # Categorize score
        category = self._categorize_score(unified_score)
        
        result = {
            "unified_score": round(unified_score, 2),
            "category": category["name"],
            "category_description": category["description"],
            "breakdown": {
                "sop_contribution": round(sop_score * weights["sop"], 2),
                "resume_contribution": round(resume_score * weights["resume"], 2),
                "academic_contribution": round(academic_score * (weights["gpa"] + weights["test_scores"]), 2),
                "visa_adjustment": round(unified_score - base_score, 2)
            },
            "base_score": round(base_score, 2),
            "visa_details": visa_result,
            "weights_used": weights
        }
        
        logger.info(f"✅ Unified Score: {unified_score:.1f} - Category: {category['name']}")
        
        return result
    
    def _categorize_score(self, score: float) -> Dict:
        """
        Categorize score into Safe/Target/Ambitious.
        
        Args:
            score: Unified admission score
        
        Returns:
            Dictionary with category name and description
        """
        thresholds = self.config["thresholds"]
        
        if score >= thresholds["safe"]:
            return {
                "name": "Safe",
                "description": "Strong candidate with high admission probability",
                "color": "green",
                "probability_range": "75-90%"
            }
        elif score >= thresholds["target"]:
            return {
                "name": "Target",
                "description": "Competitive candidate with good admission chances",
                "color": "yellow",
                "probability_range": "50-75%"
            }
        else:
            return {
                "name": "Ambitious",
                "description": "Reach schools - lower probability but still possible",
                "color": "orange",
                "probability_range": "20-50%"
            }
    
    def generate_university_probabilities(
        self,
        unified_score: float,
        universities: List[Dict],
        program_requirements: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Generate personalized admission probabilities for universities.
        
        Args:
            unified_score: Unified admission readiness score
            universities: List of university dictionaries with acceptance rates/requirements
            program_requirements: Optional program-specific requirements
        
        Returns:
            List of universities with probability estimates
        """
        results = []
        
        for uni in universities:
            uni_name = uni.get("name", "Unknown")
            acceptance_rate = uni.get("acceptance_rate", 0.5)  # Default 50%
            avg_gpa = uni.get("avg_gpa", 3.5)
            avg_test_score = uni.get("avg_test_score", 315)  # GRE or SAT equivalent
            
            # Calculate match score
            match_score = self._calculate_match_score(
                unified_score, acceptance_rate, avg_gpa, avg_test_score
            )
            
            # Estimate probability
            probability = self._estimate_admission_probability(
                unified_score, match_score, acceptance_rate
            )
            
            results.append({
                "university": uni_name,
                "probability": round(probability, 1),
                "category": "Safe" if probability >= 70 else "Target" if probability >= 50 else "Ambitious",
                "match_score": round(match_score, 2),
                "acceptance_rate": acceptance_rate * 100
            })
        
        # Sort by probability descending
        results.sort(key=lambda x: x["probability"], reverse=True)
        
        return results
    
    def _calculate_match_score(
        self,
        unified_score: float,
        acceptance_rate: float,
        avg_gpa: float,
        avg_test_score: float
    ) -> float:
        """Calculate how well candidate matches university profile."""
        # Simple matching algorithm (can be enhanced)
        base_match = unified_score
        
        # Adjust based on acceptance rate (more selective = harder match)
        selectivity_factor = 1 - (acceptance_rate * 0.5)
        adjusted_match = base_match * (1 + selectivity_factor * 0.3)
        
        return min(100, adjusted_match)
    
    def _estimate_admission_probability(
        self,
        unified_score: float,
        match_score: float,
        acceptance_rate: float
    ) -> float:
        """Estimate admission probability based on scores and acceptance rate."""
        # Base probability from unified score
        base_prob = unified_score * 0.8  # Conservative estimate
        
        # Adjust by acceptance rate
        rate_factor = math.sqrt(acceptance_rate)  # Less linear impact
        adjusted_prob = base_prob * (0.5 + rate_factor * 0.5)
        
        # Ensure reasonable bounds
        return min(95, max(5, adjusted_prob))

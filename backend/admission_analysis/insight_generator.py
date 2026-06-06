"""
Insight Generator

Generates personalized, explainable feedback and suggestions.

Features:
- SOP improvement suggestions
- Resume enhancement recommendations
- Strength highlights
- Weakness identification with actionable advice
- University-specific guidance
"""

import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class InsightGenerator:
    """
    Generates personalized insights and recommendations based on analysis results.
    
    Provides:
    - Explainable feedback on why scores changed
    - SOP improvement suggestions
    - Resume improvement suggestions
    - Strength highlights
    - Actionable advice
    """
    
    def __init__(self):
        """Initialize insight generator."""
        self._init_templates()
    
    def _init_templates(self):
        """Initialize suggestion templates."""
        
        self.sop_suggestions = {
            "low_motivation": "Consider adding more passion-driven language to demonstrate your genuine interest in the field.",
            "low_goal_clarity": "Make your career goals more specific. Include timelines, target roles, or research areas.",
            "low_confidence": "Highlight your achievements more assertively. Use strong action verbs like 'achieved', 'led', 'developed'.",
            "low_positivity": "Balance any challenges discussed with positive outcomes or lessons learned.",
            "weak_sentences": "Replace uncertain phrases like 'I think' or 'maybe' with confident, declarative statements.",
            "generic": "Add specific examples from your experience that connect to your goals and the program."
        }
        
        self.resume_suggestions = {
            "few_action_verbs": "Start bullet points with strong action verbs (e.g., 'Led', 'Developed', 'Achieved', 'Optimized').",
            "no_quantification": "Add metrics and numbers to quantify your impact (e.g., '30% improvement', '1000+ users').",
            "weak_language": "Remove passive phrases like 'responsible for' or 'helped with'. Use active voice.",
            "missing_sections": "Add key sections like Skills, Projects, or Achievements to provide a complete picture.",
            "vague_descriptions": "Be more specific about technologies used, problems solved, and outcomes achieved.",
            "no_impact": "Add words that demonstrate impact: 'significant', 'strategic', 'innovative', 'successful'."
        }
        
        self.general_tips = [
            "Tailor your SOP to each university's specific program and research areas",
            "Have your documents reviewed by mentors or advisors in your field",
            "Use concrete examples rather than general statements",
            "Proofread carefully for grammar and clarity",
            "Show how your past experiences connect to your future goals"
        ]
    
    def generate_insights(
        self,
        sop_analysis: Dict,
        resume_analysis: Dict,
        text_scores: Dict,
        unified_result: Dict,
        academic_scores: Optional[Dict] = None
    ) -> Dict:
        """
        Generate comprehensive insights and suggestions.
        
        Args:
            sop_analysis: SOP analysis results
            resume_analysis: Resume analysis results
            text_scores: Text score calculations
            unified_result: Unified score results
            academic_scores: Optional academic scores
        
        Returns:
            Dictionary with insights, suggestions, and explanations
        """
        logger.info("💡 Generating personalized insights...")
        
        # Generate SOP feedback
        sop_feedback = self._generate_sop_feedback(sop_analysis, text_scores)
        
        # Generate Resume feedback
        resume_feedback = self._generate_resume_feedback(resume_analysis, text_scores)
        
        # Generate strength highlights
        strengths = self._identify_strengths(
            sop_analysis, resume_analysis, text_scores, unified_result
        )
        
        # Generate improvement priorities
        improvements = self._prioritize_improvements(
            sop_analysis, resume_analysis, text_scores
        )
        
        # Generate score explanations
        score_explanation = self._explain_scores(unified_result, text_scores, academic_scores)
        
        # Generate action plan
        action_plan = self._create_action_plan(improvements)
        
        result = {
            "sop_feedback": sop_feedback,
            "resume_feedback": resume_feedback,
            "strengths": strengths,
            "improvements": improvements,
            "score_explanation": score_explanation,
            "action_plan": action_plan,
            "general_tips": self.general_tips[:3]  # Top 3 tips
        }
        
        logger.info("✅ Insights generated successfully")
        
        return result
    
    def _generate_sop_feedback(self, sop_analysis: Dict, text_scores: Dict) -> Dict:
        """Generate specific SOP feedback."""
        feedback = {
            "overall_assessment": "",
            "strengths": [],
            "suggestions": [],
            "strong_sentences": [],
            "weak_sentences": []
        }
        
        sop_score = text_scores.get("sop_score", 0)
        components = text_scores.get("sop_components", {})
        
        # Overall assessment
        if sop_score >= 75:
            feedback["overall_assessment"] = "Excellent SOP with strong motivation and clear goals"
        elif sop_score >= 60:
            feedback["overall_assessment"] = "Good SOP with room for minor improvements"
        elif sop_score >= 45:
            feedback["overall_assessment"] = "Fair SOP - needs significant strengthening"
        else:
            feedback["overall_assessment"] = "SOP requires major revision to be competitive"
        
        # Identify strengths
        for component, score in components.items():
            if score >= 70:
                feedback["strengths"].append(f"Strong {component.replace('_', ' ')} (Score: {score:.0f})")
        
        # Generate suggestions based on weak areas
        for component, score in components.items():
            if score < 60:
                suggestion_key = f"low_{component}"
                if suggestion_key in self.sop_suggestions:
                    feedback["suggestions"].append({
                        "area": component.replace('_', ' ').title(),
                        "score": round(score, 1),
                        "suggestion": self.sop_suggestions[suggestion_key]
                    })
        
        # Add strong/weak sentences
        feedback["strong_sentences"] = sop_analysis.get("strong_sentences", [])[:3]
        feedback["weak_sentences"] = sop_analysis.get("weak_sentences", [])[:3]
        
        # Additional suggestions
        if len(feedback["strong_sentences"]) < 2:
            feedback["suggestions"].append({
                "area": "Overall Quality",
                "suggestion": self.sop_suggestions["generic"]
            })
        
        return feedback
    
    def _generate_resume_feedback(self, resume_analysis: Dict, text_scores: Dict) -> Dict:
        """Generate specific Resume feedback."""
        feedback = {
            "overall_assessment": "",
            "strengths": [],
            "suggestions": [],
            "section_feedback": []
        }
        
        resume_score = text_scores.get("resume_score", 0)
        
        # Overall assessment
        if resume_score >= 75:
            feedback["overall_assessment"] = "Excellent resume with strong professional presentation"
        elif resume_score >= 60:
            feedback["overall_assessment"] = "Good resume with some areas for enhancement"
        elif resume_score >= 45:
            feedback["overall_assessment"] = "Resume needs strengthening in multiple areas"
        else:
            feedback["overall_assessment"] = "Resume requires major improvements"
        
        # Identify strengths from strong_points
        feedback["strengths"] = resume_analysis.get("strong_points", [])
        
        # Generate suggestions from improvement_areas
        improvement_areas = resume_analysis.get("improvement_areas", [])
        
        # Map improvement areas to specific suggestions
        for area in improvement_areas:
            area_lower = area.lower()
            
            if "weak" in area_lower or "passive" in area_lower:
                feedback["suggestions"].append({
                    "area": "Language Quality",
                    "current_issue": area,
                    "suggestion": self.resume_suggestions["weak_language"]
                })
            elif "quantif" in area_lower or "metric" in area_lower:
                feedback["suggestions"].append({
                    "area": "Quantification",
                    "current_issue": area,
                    "suggestion": self.resume_suggestions["no_quantification"]
                })
            elif "section" in area_lower:
                feedback["suggestions"].append({
                    "area": "Structure",
                    "current_issue": area,
                    "suggestion": self.resume_suggestions["missing_sections"]
                })
        
        # Section-specific feedback
        sections = resume_analysis.get("sections", {})
        for section_name, section_data in sections.items():
            score = section_data.get("score", 0)
            if score < 60:
                feedback["section_feedback"].append({
                    "section": section_name.title(),
                    "score": round(score, 1),
                    "recommendation": f"This section needs strengthening. Consider adding more details and quantifiable achievements."
                })
        
        # Add general suggestions if few specific ones
        if len(feedback["suggestions"]) < 2:
            if resume_analysis.get("action_verb_count", 0) < 5:
                feedback["suggestions"].append({
                    "area": "Action Verbs",
                    "suggestion": self.resume_suggestions["few_action_verbs"]
                })
            
            if resume_analysis.get("impact_word_count", 0) < 3:
                feedback["suggestions"].append({
                    "area": "Impact Language",
                    "suggestion": self.resume_suggestions["no_impact"]
                })
        
        return feedback
    
    def _identify_strengths(
        self,
        sop_analysis: Dict,
        resume_analysis: Dict,
        text_scores: Dict,
        unified_result: Dict
    ) -> List[str]:
        """Identify overall application strengths."""
        strengths = []
        
        # Overall score strength
        unified_score = unified_result.get("unified_score", 0)
        if unified_score >= 75:
            strengths.append(f"Strong overall profile (Score: {unified_score:.0f}/100)")
        
        # Text component strengths
        sop_score = text_scores.get("sop_score", 0)
        resume_score = text_scores.get("resume_score", 0)
        
        if sop_score >= 70:
            strengths.append("Compelling Statement of Purpose demonstrating clear goals")
        
        if resume_score >= 70:
            strengths.append("Professional resume with quantified achievements")
        
        # Specific SOP strengths
        sop_components = text_scores.get("sop_components", {})
        if sop_components.get("motivation", 0) >= 75:
            strengths.append("Excellent demonstration of passion and motivation")
        
        if sop_components.get("goal_clarity", 0) >= 75:
            strengths.append("Clear and specific career goals")
        
        # Resume specifics
        if resume_analysis.get("action_verb_count", 0) >= 10:
            strengths.append("Strong use of action-oriented language")
        
        if resume_analysis.get("quantification_count", 0) >= 5:
            strengths.append("Well-quantified achievements with measurable impact")
        
        return strengths[:6]  # Top 6 strengths
    
    def _prioritize_improvements(
        self,
        sop_analysis: Dict,
        resume_analysis: Dict,
        text_scores: Dict
    ) -> List[Dict]:
        """Prioritize improvement areas by impact."""
        improvements = []
        
        sop_components = text_scores.get("sop_components", {})
        
        # SOP improvements (high impact)
        for component, score in sop_components.items():
            if score < 50:
                improvements.append({
                    "priority": "High",
                    "area": f"SOP - {component.replace('_', ' ').title()}",
                    "current_score": round(score, 1),
                    "impact": "Significantly affects admission committee's perception",
                    "action": self.sop_suggestions.get(f"low_{component}", "Review and strengthen this area")
                })
        
        # Resume improvements
        resume_score = text_scores.get("resume_score", 0)
        if resume_score < 60:
            if resume_analysis.get("quantification_count", 0) < 3:
                improvements.append({
                    "priority": "High",
                    "area": "Resume - Quantification",
                    "current_score": resume_score,
                    "impact": "Numbers and metrics demonstrate concrete impact",
                    "action": self.resume_suggestions["no_quantification"]
                })
            
            if resume_analysis.get("action_verb_count", 0) < 5:
                improvements.append({
                    "priority": "Medium",
                    "area": "Resume - Action Verbs",
                    "current_score": resume_score,
                    "impact": "Stronger language shows leadership and initiative",
                    "action": self.resume_suggestions["few_action_verbs"]
                })
        
        # Sort by priority (High first)
        priority_order = {"High": 0, "Medium": 1, "Low": 2}
        improvements.sort(key=lambda x: priority_order.get(x["priority"], 3))
        
        return improvements[:5]  # Top 5 priorities
    
    def _explain_scores(
        self,
        unified_result: Dict,
        text_scores: Dict,
        academic_scores: Optional[Dict]
    ) -> Dict:
        """Explain score breakdown and why it is what it is."""
        explanation = {
            "unified_score": unified_result.get("unified_score", 0),
            "category": unified_result.get("category", "Unknown"),
            "breakdown": [],
            "key_factors": []
        }
        
        breakdown = unified_result.get("breakdown", {})
        
        # Explain each component contribution
        if "sop_contribution" in breakdown:
            sop_contrib = breakdown["sop_contribution"]
            explanation["breakdown"].append({
                "component": "Statement of Purpose",
                "contribution": round(sop_contrib, 1),
                "percentage": round((sop_contrib / explanation["unified_score"]) * 100 if explanation["unified_score"] > 0 else 0, 1),
                "description": "Demonstrates motivation, goals, and fit"
            })
        
        if "resume_contribution" in breakdown:
            resume_contrib = breakdown["resume_contribution"]
            explanation["breakdown"].append({
                "component": "Resume/CV",
                "contribution": round(resume_contrib, 1),
                "percentage": round((resume_contrib / explanation["unified_score"]) * 100 if explanation["unified_score"] > 0 else 0, 1),
                "description": "Shows relevant experience and achievements"
            })
        
        if "academic_contribution" in breakdown:
            academic_contrib = breakdown["academic_contribution"]
            explanation["breakdown"].append({
                "component": "Academic Performance",
                "contribution": round(academic_contrib, 1),
                "percentage": round((academic_contrib / explanation["unified_score"]) * 100 if explanation["unified_score"] > 0 else 0, 1),
                "description": "GPA and test scores demonstrate academic readiness"
            })
        
        if "visa_adjustment" in breakdown:
            visa_adj = breakdown["visa_adjustment"]
            if abs(visa_adj) > 0.5:
                explanation["breakdown"].append({
                    "component": "Visa Policy Adjustment",
                    "contribution": round(visa_adj, 1),
                    "description": f"{'Positive' if visa_adj > 0 else 'Negative'} adjustment based on target country policies"
                })
        
        # Key factors affecting score
        sop_score = text_scores.get("sop_score", 0)
        resume_score = text_scores.get("resume_score", 0)
        
        if sop_score < 60:
            explanation["key_factors"].append("SOP could be strengthened to improve overall score")
        
        if resume_score < 60:
            explanation["key_factors"].append("Resume improvements would significantly boost your profile")
        
        if academic_scores:
            academic_overall = academic_scores.get("overall_academic_score", 0)
            if academic_overall >= 80:
                explanation["key_factors"].append("Strong academic performance supports your application")
            elif academic_overall < 60:
                explanation["key_factors"].append("Academic scores are below typical admits - focus on highlighting other strengths")
        
        return explanation
    
    def _create_action_plan(self, improvements: List[Dict]) -> List[Dict]:
        """Create step-by-step action plan."""
        action_plan = []
        
        if improvements:
            # Create plan from identified improvements
            for idx, improvement in enumerate(improvements[:3], 1):  # Top 3
                action_plan.append({
                    "step": idx,
                    "priority": improvement.get("priority", "Medium"),
                    "area": improvement.get("area", "Unknown"),
                    "action": improvement.get("action", "Review this area"),
                    "estimated_impact": "+5-10 points" if improvement.get("priority") == "High" else "+3-5 points"
                })
        else:
            # If no improvements needed, provide maintenance actions
            action_plan.extend([
                {
                    "step": 1,
                    "priority": "Medium",
                    "area": "Maintain Quality",
                    "action": "Continue refining your application materials and staying current with the field",
                    "estimated_impact": "Sustained excellence"
                },
                {
                    "step": 2,
                    "priority": "Low",
                    "area": "Final Review",
                    "action": "Have trusted mentors or advisors review your complete application",
                    "estimated_impact": "Polish and confidence"
                },
                {
                    "step": 3,
                    "priority": "Low",
                    "area": "Program Research",
                    "action": "Tailor each application to specific program requirements and faculty interests",
                    "estimated_impact": "Better program fit"
                }
            ])
        
        return action_plan

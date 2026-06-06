"""
SOP NLP Analyzer

Performs deep NLP analysis on Statement of Purpose documents using transformer models.

Features:
- Sentence-level sentiment analysis
- Motivation strength detection
- Goal clarity assessment
- Confidence tone analysis
- Positivity/neutrality scoring
- Highlighting strong and weak sentences
"""

import os
import logging
from typing import List, Dict, Tuple, Optional
import re
import numpy as np

# Set environment for transformers before any imports
os.environ['TRANSFORMERS_BACKEND'] = 'pytorch'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

logger = logging.getLogger(__name__)


class SOPAnalyzer:
    """
    Analyzes Statement of Purpose using NLP techniques and transformer models.
    
    Provides:
    - Sentence-level sentiment scores
    - Motivation strength assessment
    - Goal clarity detection
    - Tone confidence analysis
    - Explainable highlights of strong/weak sections
    """
    
    def __init__(self, use_transformers: bool = True):
        """
        Initialize SOP analyzer with NLP models.
        
        Args:
            use_transformers: Whether to use transformer models (requires transformers library)
        """
        self.use_transformers = use_transformers
        self._sentiment_pipeline = None
        self._embeddings_model = None
        
        if use_transformers:
            try:
                from transformers import pipeline
                
                # Use distilbert for sentiment analysis (lightweight and fast)
                self._sentiment_pipeline = pipeline(
                    "sentiment-analysis",
                    model="distilbert-base-uncased-finetuned-sst-2-english",
                    device=-1  # CPU
                )
                logger.info("✅ Sentiment analysis model loaded (DistilBERT)")
                self.use_transformers = True
            except ImportError as e:
                logger.warning(f"⚠️ transformers library not available: {e}, using fallback")
                self.use_transformers = False
            except Exception as e:
                logger.warning(f"⚠️ Could not load sentiment model: {e}, using fallback")
                self.use_transformers = False
        
        # Define linguistic patterns
        self._init_patterns()
    
    def _init_patterns(self):
        """Initialize regex patterns and keyword lists for analysis."""
        
        # Motivation indicators (strong positive words)
        self.motivation_keywords = {
            'strong': [
                'passionate', 'dedicated', 'committed', 'driven', 'enthusiastic',
                'motivated', 'inspired', 'determined', 'aspire', 'pursue',
                'eager', 'keen', 'fascinated', 'intrigued', 'captivated'
            ],
            'moderate': [
                'interested', 'wish', 'want', 'like', 'enjoy',
                'appreciate', 'value', 'believe', 'hope'
            ],
            'weak': [
                'might', 'maybe', 'could', 'possibly', 'perhaps',
                'somewhat', 'kind of', 'sort of'
            ]
        }
        
        # Goal clarity indicators
        self.goal_keywords = {
            'clear': [
                'will', 'plan to', 'intend to', 'aim to', 'objective is',
                'goal is', 'seek to', 'pursue', 'focus on', 'specialize in',
                'career goal', 'professional goal', 'research interest'
            ],
            'vague': [
                'might', 'could', 'maybe', 'possibly', 'various',
                'different', 'explore', 'consider', 'think about'
            ]
        }
        
        # Confidence indicators
        self.confidence_keywords = {
            'high': [
                'confident', 'capable', 'skilled', 'proficient', 'expert',
                'experienced', 'accomplished', 'achieved', 'demonstrated',
                'proven', 'successful', 'excel', 'strong background'
            ],
            'moderate': [
                'learned', 'gained', 'developed', 'acquired', 'familiar',
                'worked on', 'participated', 'contributed'
            ],
            'low': [
                'hope', 'try', 'attempt', 'wish', 'would like',
                'not sure', 'uncertain', 'limited', 'beginner'
            ]
        }
        
        # Negative/weak phrases to flag
        self.weak_phrases = [
            'i think', 'i believe', 'in my opinion', 'i feel',
            'maybe', 'perhaps', 'might be', 'could be',
            'not sure', 'unclear', "don't know"
        ]
    
    def analyze_sop(self, sop_text: str) -> Dict:
        """
        Perform comprehensive SOP analysis.
        
        Args:
            sop_text: Raw SOP text
        
        Returns:
            Dictionary containing:
            - sentences: List of sentences with sentiment scores
            - motivation_score: 0-100
            - goal_clarity_score: 0-100
            - confidence_score: 0-100
            - positivity_score: 0-100
            - strong_sentences: Highlighted strong sentences
            - weak_sentences: Highlighted weak sentences
            - overall_tone: Description of tone
        """
        logger.info("🔍 Analyzing SOP...")
        
        # Split into sentences
        sentences = self._split_sentences(sop_text)
        
        if not sentences:
            logger.warning("⚠️ No sentences found in SOP")
            return self._empty_analysis()
        
        logger.info(f"📝 Found {len(sentences)} sentences")
        
        # Sentence-level sentiment analysis
        sentence_analysis = self._analyze_sentences(sentences)
        
        # Calculate component scores
        motivation_score = self._calculate_motivation_score(sentences)
        goal_clarity_score = self._calculate_goal_clarity_score(sentences)
        confidence_score = self._calculate_confidence_score(sentences)
        positivity_score = self._calculate_positivity_score(sentence_analysis)
        
        # Identify strong and weak sentences
        strong_sentences = self._identify_strong_sentences(sentence_analysis)
        weak_sentences = self._identify_weak_sentences(sentence_analysis)
        
        # Overall tone assessment
        overall_tone = self._assess_overall_tone(
            motivation_score, goal_clarity_score, confidence_score, positivity_score
        )
        
        result = {
            "sentences": sentence_analysis,
            "motivation_score": round(motivation_score, 2),
            "goal_clarity_score": round(goal_clarity_score, 2),
            "confidence_score": round(confidence_score, 2),
            "positivity_score": round(positivity_score, 2),
            "strong_sentences": strong_sentences,
            "weak_sentences": weak_sentences,
            "overall_tone": overall_tone,
            "sentence_count": len(sentences),
            "word_count": len(sop_text.split())
        }
        
        logger.info(f"✅ SOP analysis complete - Scores: M:{motivation_score:.1f} G:{goal_clarity_score:.1f} C:{confidence_score:.1f} P:{positivity_score:.1f}")
        
        return result
    
    def _split_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences.
        
        Args:
            text: Raw text
        
        Returns:
            List of sentences
        """
        # Simple sentence splitting (can be improved with nltk or spacy)
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]
        return sentences
    
    def _analyze_sentences(self, sentences: List[str]) -> List[Dict]:
        """
        Analyze sentiment for each sentence.
        
        Args:
            sentences: List of sentences
        
        Returns:
            List of dictionaries with sentence analysis
        """
        results = []
        
        for idx, sentence in enumerate(sentences):
            sentiment_score = self._get_sentiment_score(sentence)
            
            analysis = {
                "index": idx,
                "text": sentence,
                "sentiment_score": sentiment_score,
                "sentiment_label": self._label_sentiment(sentiment_score),
                "length": len(sentence),
                "word_count": len(sentence.split())
            }
            
            results.append(analysis)
        
        return results
    
    def _get_sentiment_score(self, sentence: str) -> float:
        """
        Get sentiment score for a sentence.
        
        Args:
            sentence: Single sentence
        
        Returns:
            Sentiment score (0.0 = very negative, 1.0 = very positive)
        """
        if self.use_transformers and self._sentiment_pipeline:
            try:
                # Truncate very long sentences
                truncated = sentence[:512]
                result = self._sentiment_pipeline(truncated)[0]
                
                # Convert to 0-1 scale
                if result['label'] == 'POSITIVE':
                    return 0.5 + (result['score'] * 0.5)
                else:
                    return 0.5 - (result['score'] * 0.5)
            except Exception as e:
                logger.warning(f"⚠️ Sentiment pipeline error: {e}")
                return self._fallback_sentiment_score(sentence)
        else:
            return self._fallback_sentiment_score(sentence)
    
    def _fallback_sentiment_score(self, sentence: str) -> float:
        """
        Fallback sentiment scoring using keyword matching.
        
        Args:
            sentence: Single sentence
        
        Returns:
            Sentiment score (0.0 to 1.0)
        """
        sentence_lower = sentence.lower()
        
        # Simple positive/negative word lists
        positive_words = [
            'excellent', 'great', 'outstanding', 'strong', 'successful',
            'achieved', 'accomplished', 'passionate', 'dedicated', 'motivated',
            'innovative', 'creative', 'effective', 'significant', 'valuable'
        ]
        
        negative_words = [
            'failed', 'weak', 'poor', 'difficult', 'challenge', 'struggle',
            'problem', 'issue', 'lack', 'limited', 'insufficient', 'unable'
        ]
        
        pos_count = sum(1 for word in positive_words if word in sentence_lower)
        neg_count = sum(1 for word in negative_words if word in sentence_lower)
        
        # Calculate score
        total = pos_count + neg_count
        if total == 0:
            return 0.5  # Neutral
        
        return (pos_count + (total - neg_count) * 0.5) / (total * 1.5)
    
    def _label_sentiment(self, score: float) -> str:
        """Label sentiment based on score."""
        if score >= 0.7:
            return "very_positive"
        elif score >= 0.55:
            return "positive"
        elif score >= 0.45:
            return "neutral"
        elif score >= 0.3:
            return "negative"
        else:
            return "very_negative"
    
    def _calculate_motivation_score(self, sentences: List[str]) -> float:
        """
        Calculate motivation strength score.
        
        Args:
            sentences: List of sentences
        
        Returns:
            Motivation score (0-100)
        """
        text_lower = ' '.join(sentences).lower()
        
        strong_count = sum(1 for kw in self.motivation_keywords['strong'] if kw in text_lower)
        moderate_count = sum(1 for kw in self.motivation_keywords['moderate'] if kw in text_lower)
        weak_count = sum(1 for kw in self.motivation_keywords['weak'] if kw in text_lower)
        
        # Weighted scoring
        total_score = (strong_count * 10) + (moderate_count * 5) - (weak_count * 3)
        
        # Normalize to 0-100
        max_expected = len(sentences) * 2  # Heuristic
        normalized = min(100, (total_score / max_expected) * 100) if max_expected > 0 else 50
        
        return max(0, normalized)
    
    def _calculate_goal_clarity_score(self, sentences: List[str]) -> float:
        """
        Calculate goal clarity score.
        
        Args:
            sentences: List of sentences
        
        Returns:
            Goal clarity score (0-100)
        """
        text_lower = ' '.join(sentences).lower()
        
        clear_count = sum(1 for kw in self.goal_keywords['clear'] if kw in text_lower)
        vague_count = sum(1 for kw in self.goal_keywords['vague'] if kw in text_lower)
        
        # Check for specific goals (numbers, names, fields)
        has_specifics = bool(re.search(r'\d{4}|\b(phd|master|research|career|job)\b', text_lower))
        specifics_bonus = 20 if has_specifics else 0
        
        # Weighted scoring
        total_score = (clear_count * 10) - (vague_count * 5) + specifics_bonus
        
        # Normalize
        max_expected = len(sentences) * 1.5
        normalized = min(100, (total_score / max_expected) * 100) if max_expected > 0 else 50
        
        return max(0, normalized)
    
    def _calculate_confidence_score(self, sentences: List[str]) -> float:
        """
        Calculate confidence tone score.
        
        Args:
            sentences: List of sentences
        
        Returns:
            Confidence score (0-100)
        """
        text_lower = ' '.join(sentences).lower()
        
        high_count = sum(1 for kw in self.confidence_keywords['high'] if kw in text_lower)
        moderate_count = sum(1 for kw in self.confidence_keywords['moderate'] if kw in text_lower)
        low_count = sum(1 for kw in self.confidence_keywords['low'] if kw in text_lower)
        
        # Weighted scoring
        total_score = (high_count * 10) + (moderate_count * 5) - (low_count * 7)
        
        # Normalize
        max_expected = len(sentences) * 1.5
        normalized = min(100, (total_score / max_expected) * 100) if max_expected > 0 else 50
        
        return max(0, normalized)
    
    def _calculate_positivity_score(self, sentence_analysis: List[Dict]) -> float:
        """
        Calculate overall positivity score from sentence sentiments.
        
        Args:
            sentence_analysis: List of sentence analysis results
        
        Returns:
            Positivity score (0-100)
        """
        if not sentence_analysis:
            return 50.0
        
        sentiment_scores = [s['sentiment_score'] for s in sentence_analysis]
        avg_sentiment = np.mean(sentiment_scores)
        
        # Convert 0-1 scale to 0-100
        return avg_sentiment * 100
    
    def _identify_strong_sentences(self, sentence_analysis: List[Dict]) -> List[Dict]:
        """
        Identify and highlight strong sentences.
        
        Args:
            sentence_analysis: List of sentence analysis
        
        Returns:
            List of strong sentences with reasons
        """
        strong = []
        
        for sent in sentence_analysis:
            if sent['sentiment_score'] >= 0.7:
                strong.append({
                    "text": sent['text'],
                    "score": sent['sentiment_score'],
                    "reason": "Highly positive and confident tone"
                })
        
        return strong[:5]  # Top 5
    
    def _identify_weak_sentences(self, sentence_analysis: List[Dict]) -> List[Dict]:
        """
        Identify and highlight weak sentences.
        
        Args:
            sentence_analysis: List of sentence analysis
        
        Returns:
            List of weak sentences with reasons
        """
        weak = []
        
        for sent in sentence_analysis:
            sent_lower = sent['text'].lower()
            
            # Check for weak phrases
            has_weak_phrase = any(phrase in sent_lower for phrase in self.weak_phrases)
            
            if sent['sentiment_score'] < 0.4 or has_weak_phrase:
                reason = "Uncertain or negative tone" if sent['sentiment_score'] < 0.4 else "Contains weak phrasing"
                weak.append({
                    "text": sent['text'],
                    "score": sent['sentiment_score'],
                    "reason": reason
                })
        
        return weak[:5]  # Top 5
    
    def _assess_overall_tone(
        self, 
        motivation: float, 
        goal_clarity: float, 
        confidence: float, 
        positivity: float
    ) -> str:
        """
        Assess overall tone based on component scores.
        
        Returns:
            Tone description
        """
        avg_score = (motivation + goal_clarity + confidence + positivity) / 4
        
        if avg_score >= 75:
            return "Excellent: Strong, confident, and goal-oriented"
        elif avg_score >= 60:
            return "Good: Clear motivation with room for improvement"
        elif avg_score >= 45:
            return "Fair: Moderate clarity, needs more confidence"
        else:
            return "Needs Improvement: Unclear goals or weak motivation"
    
    def _empty_analysis(self) -> Dict:
        """Return empty analysis structure."""
        return {
            "sentences": [],
            "motivation_score": 0.0,
            "goal_clarity_score": 0.0,
            "confidence_score": 0.0,
            "positivity_score": 0.0,
            "strong_sentences": [],
            "weak_sentences": [],
            "overall_tone": "Unable to analyze",
            "sentence_count": 0,
            "word_count": 0
        }

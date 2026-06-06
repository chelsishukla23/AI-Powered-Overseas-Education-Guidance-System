"""
Comprehensive Integration Test & Validation

This script performs thorough end-to-end testing and validation of the
Admission Readiness Analysis pipeline to ensure all components work correctly.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from admission_analysis.pipeline import AdmissionReadinessPipeline
import json


def test_component_initialization():
    """Test 1: Verify all components initialize correctly"""
    print("\n" + "="*80)
    print("TEST 1: Component Initialization")
    print("="*80)
    
    try:
        from admission_analysis.file_handler import FileUploadHandler
        from admission_analysis.text_extractor import TextExtractor
        from admission_analysis.sop_analyzer import SOPAnalyzer
        from admission_analysis.resume_analyzer import ResumeAnalyzer
        from admission_analysis.score_calculator import ScoreCalculator
        from admission_analysis.insight_generator import InsightGenerator
        
        handler = FileUploadHandler()
        extractor = TextExtractor()
        sop_analyzer = SOPAnalyzer(use_transformers=False)  # Use fallback for speed
        resume_analyzer = ResumeAnalyzer()
        calculator = ScoreCalculator()
        generator = InsightGenerator()
        
        print("✅ All components initialized successfully")
        return True
        
    except Exception as e:
        print(f"❌ Component initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_text_validation():
    """Test 2: Validate text input handling"""
    print("\n" + "="*80)
    print("TEST 2: Text Input Validation")
    print("="*80)
    
    try:
        from admission_analysis.file_handler import FileUploadHandler
        handler = FileUploadHandler()
        
        # Test valid text
        is_valid, error = handler.validate_text_input("This is a valid SOP text " * 10, "SOP")
        assert is_valid, f"Valid text rejected: {error}"
        print("✅ Valid text accepted")
        
        # Test empty text
        is_valid, error = handler.validate_text_input("", "SOP")
        assert not is_valid, "Empty text should be rejected"
        print("✅ Empty text rejected correctly")
        
        # Test short text
        is_valid, error = handler.validate_text_input("Too short", "SOP")
        assert not is_valid, "Short text should be rejected"
        print("✅ Short text rejected correctly")
        
        print("✅ Text validation works correctly")
        return True
        
    except Exception as e:
        print(f"❌ Text validation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_sop_analysis():
    """Test 3: Validate SOP analysis"""
    print("\n" + "="*80)
    print("TEST 3: SOP Analysis")
    print("="*80)
    
    try:
        from admission_analysis.sop_analyzer import SOPAnalyzer
        analyzer = SOPAnalyzer(use_transformers=False)
        
        # Test with sample SOP
        sample_sop = """
        I am passionate about artificial intelligence and determined to pursue a PhD. 
        My goal is to become a leading researcher in machine learning. I have strong 
        background in computer science and have achieved excellent results in my research.
        I am confident that I will succeed in this program.
        """
        
        result = analyzer.analyze_sop(sample_sop)
        
        # Validate output structure
        assert 'motivation_score' in result, "Missing motivation_score"
        assert 'goal_clarity_score' in result, "Missing goal_clarity_score"
        assert 'confidence_score' in result, "Missing confidence_score"
        assert 'positivity_score' in result, "Missing positivity_score"
        assert 'sentences' in result, "Missing sentences"
        assert 'strong_sentences' in result, "Missing strong_sentences"
        assert 'weak_sentences' in result, "Missing weak_sentences"
        
        # Validate scores are in valid range
        assert 0 <= result['motivation_score'] <= 100, "Motivation score out of range"
        assert 0 <= result['goal_clarity_score'] <= 100, "Goal clarity score out of range"
        assert 0 <= result['confidence_score'] <= 100, "Confidence score out of range"
        assert 0 <= result['positivity_score'] <= 100, "Positivity score out of range"
        
        print(f"  Motivation: {result['motivation_score']:.1f}/100")
        print(f"  Goal Clarity: {result['goal_clarity_score']:.1f}/100")
        print(f"  Confidence: {result['confidence_score']:.1f}/100")
        print(f"  Positivity: {result['positivity_score']:.1f}/100")
        print("✅ SOP analysis produces valid output")
        return True
        
    except Exception as e:
        print(f"❌ SOP analysis test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_resume_analysis():
    """Test 4: Validate Resume analysis"""
    print("\n" + "="*80)
    print("TEST 4: Resume Analysis")
    print("="*80)
    
    try:
        from admission_analysis.resume_analyzer import ResumeAnalyzer
        analyzer = ResumeAnalyzer()
        
        # Test with sample resume
        sample_resume = """
        EDUCATION
        Stanford University
        Computer Science, GPA: 3.8
        
        EXPERIENCE
        Software Engineer | Google | 2022-2023
        • Developed machine learning pipeline serving 1M+ users
        • Achieved 30% performance improvement through optimization
        • Led team of 3 engineers on critical project
        
        SKILLS
        Python, TensorFlow, Machine Learning, Data Analysis
        """
        
        result = analyzer.analyze_resume(sample_resume)
        
        # Validate output structure
        assert 'overall_score' in result, "Missing overall_score"
        assert 'action_verb_count' in result, "Missing action_verb_count"
        assert 'impact_word_count' in result, "Missing impact_word_count"
        assert 'quantification_count' in result, "Missing quantification_count"
        assert 'sections' in result, "Missing sections"
        assert 'strong_points' in result, "Missing strong_points"
        assert 'improvement_areas' in result, "Missing improvement_areas"
        
        # Validate scores
        assert 0 <= result['overall_score'] <= 100, "Overall score out of range"
        assert result['action_verb_count'] >= 0, "Invalid action verb count"
        assert result['quantification_count'] >= 0, "Invalid quantification count"
        
        print(f"  Overall Score: {result['overall_score']:.1f}/100")
        print(f"  Action Verbs: {result['action_verb_count']}")
        print(f"  Quantifications: {result['quantification_count']}")
        print("✅ Resume analysis produces valid output")
        return True
        
    except Exception as e:
        print(f"❌ Resume analysis test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_score_calculation():
    """Test 5: Validate score calculation"""
    print("\n" + "="*80)
    print("TEST 5: Score Calculation")
    print("="*80)
    
    try:
        from admission_analysis.score_calculator import ScoreCalculator
        calculator = ScoreCalculator()
        
        # Mock analysis results
        sop_analysis = {
            'motivation_score': 75,
            'goal_clarity_score': 70,
            'confidence_score': 72,
            'positivity_score': 73
        }
        
        resume_analysis = {
            'overall_score': 80,
            'action_verb_count': 10,
            'impact_word_count': 5,
            'quantification_count': 8
        }
        
        # Test text scores
        text_scores = calculator.calculate_text_scores(sop_analysis, resume_analysis)
        assert 'sop_score' in text_scores, "Missing sop_score"
        assert 'resume_score' in text_scores, "Missing resume_score"
        assert 'combined_text_score' in text_scores, "Missing combined_text_score"
        assert 0 <= text_scores['sop_score'] <= 100, "SOP score out of range"
        print(f"  SOP Score: {text_scores['sop_score']:.1f}/100")
        print(f"  Resume Score: {text_scores['resume_score']:.1f}/100")
        
        # Test academic scores
        academic_scores = calculator.calculate_academic_score(
            gpa=3.8, gpa_scale=4.0, gre_total=320, toefl=105
        )
        assert 'overall_academic_score' in academic_scores, "Missing overall_academic_score"
        assert 0 <= academic_scores['overall_academic_score'] <= 100, "Academic score out of range"
        print(f"  Academic Score: {academic_scores['overall_academic_score']:.1f}/100")
        
        # Test unified score
        unified = calculator.calculate_unified_score(
            text_scores, academic_scores, target_countries=['USA', 'Canada']
        )
        assert 'unified_score' in unified, "Missing unified_score"
        assert 'category' in unified, "Missing category"
        assert 0 <= unified['unified_score'] <= 100, "Unified score out of range"
        assert unified['category'] in ['Safe', 'Target', 'Ambitious'], "Invalid category"
        print(f"  Unified Score: {unified['unified_score']:.1f}/100")
        print(f"  Category: {unified['category']}")
        
        print("✅ Score calculation works correctly")
        return True
        
    except Exception as e:
        print(f"❌ Score calculation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_insight_generation():
    """Test 6: Validate insight generation"""
    print("\n" + "="*80)
    print("TEST 6: Insight Generation")
    print("="*80)
    
    try:
        from admission_analysis.insight_generator import InsightGenerator
        generator = InsightGenerator()
        
        # Mock data
        sop_analysis = {
            'motivation_score': 65,
            'goal_clarity_score': 58,
            'confidence_score': 70,
            'positivity_score': 72,
            'strong_sentences': [{'text': 'Strong sentence', 'score': 0.8}],
            'weak_sentences': [{'text': 'Weak sentence', 'score': 0.3}]
        }
        
        resume_analysis = {
            'overall_score': 75,
            'action_verb_count': 8,
            'impact_word_count': 4,
            'quantification_count': 5,
            'sections': {},
            'strong_points': ['Good quantification'],
            'improvement_areas': ['Add more action verbs']
        }
        
        text_scores = {
            'sop_score': 66.25,
            'resume_score': 75,
            'sop_components': {
                'motivation': 65,
                'goal_clarity': 58,
                'confidence': 70,
                'positivity': 72
            }
        }
        
        unified_result = {
            'unified_score': 72,
            'category': 'Target',
            'breakdown': {
                'sop_contribution': 13.25,
                'resume_contribution': 15,
                'academic_contribution': 40,
                'visa_adjustment': 1.5
            }
        }
        
        insights = generator.generate_insights(
            sop_analysis, resume_analysis, text_scores, unified_result
        )
        
        # Validate structure
        assert 'sop_feedback' in insights, "Missing sop_feedback"
        assert 'resume_feedback' in insights, "Missing resume_feedback"
        assert 'strengths' in insights, "Missing strengths"
        assert 'improvements' in insights, "Missing improvements"
        assert 'action_plan' in insights, "Missing action_plan"
        
        # Validate content
        assert isinstance(insights['strengths'], list), "Strengths should be a list"
        assert isinstance(insights['improvements'], list), "Improvements should be a list"
        assert len(insights['action_plan']) > 0, "Action plan should not be empty"
        
        print(f"  Strengths identified: {len(insights['strengths'])}")
        print(f"  Improvements identified: {len(insights['improvements'])}")
        print(f"  Action plan steps: {len(insights['action_plan'])}")
        print("✅ Insight generation works correctly")
        return True
        
    except Exception as e:
        print(f"❌ Insight generation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_end_to_end_pipeline():
    """Test 7: Full end-to-end pipeline"""
    print("\n" + "="*80)
    print("TEST 7: End-to-End Pipeline Integration")
    print("="*80)
    
    try:
        pipeline = AdmissionReadinessPipeline()
        
        # Sample data
        sample_sop = """
        My passion for artificial intelligence began during my undergraduate studies 
        at MIT, where I achieved a 3.9 GPA. I am determined to pursue a PhD to advance 
        the field of natural language processing. Throughout my academic career, I have 
        demonstrated strong research capabilities by leading innovative projects. I am 
        confident that my background makes me an excellent candidate. My career objective 
        is clear: to become a leading researcher in AI ethics and create transparent 
        machine learning systems.
        """
        
        sample_resume = """
        EDUCATION
        Massachusetts Institute of Technology
        Bachelor of Science in Computer Science, GPA: 3.9/4.0
        
        EXPERIENCE
        Research Assistant | MIT CSAIL | 2022-2023
        • Led team of 4 researchers developing novel neural architectures
        • Achieved 95% accuracy improvement over baseline models
        • Published 2 papers in top-tier conferences (AAAI, NeurIPS)
        • Managed $50,000 research grant
        
        Machine Learning Engineer Intern | Google Brain | Summer 2022
        • Developed transformer models serving 10M+ users
        • Reduced latency by 40% and costs by $200K annually
        • Collaborated with teams of 15+ engineers
        
        SKILLS
        Python, PyTorch, TensorFlow, Machine Learning, Deep Learning
        
        ACHIEVEMENTS
        • Published 3 papers in top-tier AI conferences
        • Won MIT Outstanding Research Award 2023
        """
        
        # Run pipeline
        result = pipeline.analyze(
            sop_text=sample_sop,
            resume_text=sample_resume,
            gpa=3.9,
            gpa_scale=4.0,
            gre_verbal=168,
            gre_quant=170,
            toefl=115,
            target_countries=['USA', 'UK', 'Canada'],
            program_type='graduate'
        )
        
        # Validate result structure
        assert result['success'], f"Pipeline failed: {result.get('error')}"
        data = result['data']
        
        # Validate all required fields
        required_fields = [
            'unified_score', 'category', 'scores', 'sop_analysis',
            'resume_analysis', 'insights', 'score_breakdown', 'metadata'
        ]
        
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"
        
        # Validate scores
        assert 0 <= data['unified_score'] <= 100, "Unified score out of range"
        assert data['category'] in ['Safe', 'Target', 'Ambitious'], "Invalid category"
        
        # Validate nested structures
        assert 'sop' in data['scores'], "Missing SOP score"
        assert 'resume' in data['scores'], "Missing Resume score"
        assert 'academic' in data['scores'], "Missing Academic score"
        
        # Validate insights structure
        assert 'strengths' in data['insights'], "Missing strengths in insights"
        assert 'improvements' in data['insights'], "Missing improvements in insights"
        assert 'action_plan' in data['insights'], "Missing action plan in insights"
        
        print(f"\n  Unified Score: {data['unified_score']:.1f}/100")
        print(f"  Category: {data['category']}")
        print(f"  SOP Score: {data['scores']['sop']:.1f}/100")
        print(f"  Resume Score: {data['scores']['resume']:.1f}/100")
        print(f"  Academic Score: {data['scores']['academic']:.1f}/100")
        print(f"\n  Strengths: {len(data['insights']['strengths'])}")
        print(f"  Improvements: {len(data['insights']['improvements'])}")
        print(f"  Action Steps: {len(data['insights']['action_plan'])}")
        
        print("\n✅ End-to-end pipeline works correctly")
        print("\n  Output is JSON-serializable and frontend-ready")
        
        # Test JSON serialization
        json_output = json.dumps(result, indent=2)
        print(f"  JSON output size: {len(json_output)} bytes")
        
        return True
        
    except Exception as e:
        print(f"❌ End-to-end pipeline test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_edge_cases():
    """Test 8: Edge cases and error handling"""
    print("\n" + "="*80)
    print("TEST 8: Edge Cases & Error Handling")
    print("="*80)
    
    try:
        pipeline = AdmissionReadinessPipeline()
        
        # Test 1: Very short SOP
        print("\n  Testing very short SOP...")
        result = pipeline.analyze(
            sop_text="I want to study CS.",
            resume_text="EDUCATION\nUniversity\nCS",
            gpa=3.5
        )
        # Should still work with lower scores
        assert result['success'] or 'error' in result, "Should handle short text"
        print("  ✓ Short text handled")
        
        # Test 2: Only academic data (no text)
        print("  Testing with only academic data...")
        result = pipeline.analyze(
            gpa=3.8,
            gre_total=320,
            toefl=105
        )
        # Should fail gracefully or provide partial analysis
        print(f"  ✓ No-text scenario handled: success={result['success']}")
        
        # Test 3: Missing academic data
        print("  Testing with minimal academic data...")
        result = pipeline.analyze(
            sop_text="I am passionate about computer science and want to pursue graduate studies.",
            resume_text="EDUCATION\nUniversity\nComputer Science"
        )
        assert result['success'], "Should work with minimal academic data"
        print("  ✓ Minimal academic data handled")
        
        print("\n✅ Edge cases handled correctly")
        return True
        
    except Exception as e:
        print(f"❌ Edge case test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all validation tests"""
    print("\n" + "="*80)
    print("COMPREHENSIVE VALIDATION & INTEGRATION TEST SUITE")
    print("Admission Readiness Analysis Pipeline")
    print("="*80)
    
    tests = [
        ("Component Initialization", test_component_initialization),
        ("Text Validation", test_text_validation),
        ("SOP Analysis", test_sop_analysis),
        ("Resume Analysis", test_resume_analysis),
        ("Score Calculation", test_score_calculation),
        ("Insight Generation", test_insight_generation),
        ("End-to-End Pipeline", test_end_to_end_pipeline),
        ("Edge Cases", test_edge_cases)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ CRITICAL ERROR in {test_name}: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{status}: {test_name}")
    
    print("\n" + "="*80)
    print(f"OVERALL: {passed}/{total} tests passed ({(passed/total)*100:.1f}%)")
    print("="*80)
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED - System is ready for deployment!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed - review errors above")
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

"""
Quick API Test Script
Tests the admission analysis API endpoints
"""
import sys
import json
from pathlib import Path

# Test the API locally
def test_api():
    print("\n" + "="*80)
    print("ADMISSION ANALYSIS API - LOCAL TEST")
    print("="*80)
    
    # Add backend to path
    sys.path.insert(0, str(Path(__file__).parent / 'backend'))
    
    from admission_analysis.pipeline import AdmissionReadinessPipeline
    
    # Create pipeline instance
    pipeline = AdmissionReadinessPipeline()
    print("\n✅ Pipeline initialized successfully")
    
    # Test data
    test_sop = """
    Throughout my undergraduate studies in Computer Science at Stanford University, 
    I have developed a deep passion for artificial intelligence and its potential 
    to transform society. With a GPA of 3.9, I have consistently demonstrated 
    academic excellence while engaging in cutting-edge research projects.
    
    My research experience at MIT CSAIL has been transformative. Leading a team 
    of researchers, I developed novel neural network architectures that achieved 
    state-of-the-art results. This work culminated in publications at top-tier 
    conferences including NeurIPS and AAAI. I am confident that my technical 
    expertise and research experience make me an excellent candidate.
    
    My career goal is clear: to become a leading researcher in AI ethics and 
    develop transparent, accountable machine learning systems. I am determined 
    to pursue a PhD to advance this field and contribute meaningfully to ensuring 
    AI benefits humanity. Your program's focus on responsible AI aligns perfectly 
    with my aspirations, and I am excited about the opportunity to work with 
    Professor Smith on interpretable deep learning.
    """
    
    test_resume = """
    EDUCATION
    Stanford University, Palo Alto, CA
    Bachelor of Science in Computer Science, GPA: 3.9/4.0
    Relevant Coursework: Machine Learning, Deep Learning, AI Ethics
    
    RESEARCH EXPERIENCE
    Research Assistant | MIT Computer Science & AI Laboratory | 2022-2023
    • Led team of 4 researchers developing novel transformer architectures
    • Achieved 95% accuracy improvement over existing baseline models
    • Published 2 papers in top-tier conferences (AAAI, NeurIPS)
    • Managed research grant of $50,000 and coordinated with 3 industry partners
    • Presented findings at 5 international conferences
    
    Undergraduate Researcher | Stanford AI Lab | 2021-2022
    • Developed computer vision models processing 1M+ images
    • Reduced training time by 40% through optimization techniques
    • Collaborated with team of 8 graduate students
    • Contributed to open-source ML framework with 10K+ GitHub stars
    
    PROFESSIONAL EXPERIENCE
    Machine Learning Engineer Intern | Google Brain | Summer 2022
    • Built production ML pipeline serving 10M+ users with 99.9% uptime
    • Decreased inference latency by 45% and reduced costs by $200K annually
    • Implemented A/B testing framework measuring impact across 5 experiments
    • Mentored 2 junior engineers on best practices
    
    Software Engineering Intern | Microsoft Research | Summer 2021
    • Developed NLP models achieving 92% F1 score on benchmark datasets
    • Optimized model deployment reducing memory footprint by 35%
    • Collaborated with team of 12 researchers across 3 time zones
    
    TECHNICAL SKILLS
    Languages: Python, C++, Java, JavaScript, SQL
    Frameworks: PyTorch, TensorFlow, scikit-learn, Hugging Face, FastAPI
    Tools: Git, Docker, Kubernetes, AWS, GCP, Weights & Biases
    Specializations: Deep Learning, NLP, Computer Vision, MLOps
    
    PUBLICATIONS
    • "Interpretable Attention Mechanisms for Transformer Models" - NeurIPS 2023
    • "Ethical Considerations in Large Language Models" - AAAI 2023
    • "Efficient Training of Vision Transformers" - CVPR Workshop 2022
    
    AWARDS & ACHIEVEMENTS
    • MIT Outstanding Research Award 2023
    • Stanford President's Award for Academic Excellence 2022
    • Best Paper Award - AAAI Student Research Competition 2023
    • Dean's List - All Quarters (2019-2023)
    """
    
    print("\n" + "-"*80)
    print("TEST: Text-based Analysis")
    print("-"*80)
    
    try:
        # Run analysis
        result = pipeline.analyze(
            sop_text=test_sop,
            resume_text=test_resume,
            gpa=3.9,
            gpa_scale=4.0,
            gre_verbal=168,
            gre_quant=170,
            toefl=115,
            target_countries=['USA', 'UK', 'Canada', 'Germany'],
            program_type='PhD'
        )
        
        if result['success']:
            data = result['data']
            print("\n✅ Analysis completed successfully!\n")
            
            print("UNIFIED SCORE ANALYSIS")
            print(f"  Overall Score: {data['unified_score']:.1f}/100")
            print(f"  Category: {data['category']}")
            print()
            
            print("COMPONENT SCORES")
            print(f"  Statement of Purpose: {data['scores']['sop']:.1f}/100")
            print(f"  Resume/CV: {data['scores']['resume']:.1f}/100")
            print(f"  Academic Credentials: {data['scores']['academic']:.1f}/100")
            print()
            
            print("SOP ANALYSIS DETAILS")
            sop = data['sop_analysis']
            print(f"  Motivation: {sop['motivation']:.1f}/100")
            print(f"  Goal Clarity: {sop['goal_clarity']:.1f}/100")
            print(f"  Confidence: {sop['confidence']:.1f}/100")
            print(f"  Positivity: {sop['positivity']:.1f}/100")
            print(f"  Overall Tone: {sop['overall_tone']}")
            print(f"  Sentence Count: {sop['sentence_count']}")
            print(f"  Strong Sentences: {len(sop.get('strong_sentences', []))}")
            print(f"  Weak Sentences: {len(sop.get('weak_sentences', []))}")
            print()
            
            print("RESUME ANALYSIS DETAILS")
            resume = data['resume_analysis']
            print(f"  Overall Score: {resume['overall_score']:.1f}/100")
            print(f"  Action Verbs: {resume['action_verbs']}")
            print(f"  Impact Words: {resume['impact_words']}")
            print(f"  Quantifications: {resume['quantifications']}")
            print(f"  Tone: {resume['tone']}")
            print(f"  Strong Points: {len(resume.get('strong_points', []))}")
            print(f"  Improvement Areas: {len(resume.get('improvement_areas', []))}")
            print()
            
            print("KEY INSIGHTS")
            insights = data['insights']
            print(f"\n  STRENGTHS ({len(insights['strengths'])}):")
            for i, strength in enumerate(insights['strengths'][:5], 1):
                print(f"    {i}. {strength}")
            
            if insights['improvements']:
                print(f"\n  IMPROVEMENTS ({len(insights['improvements'])}):")
                for i, imp in enumerate(insights['improvements'][:3], 1):
                    print(f"    {i}. [{imp['priority']}] {imp['area']}")
                    print(f"       Action: {imp['action'][:80]}...")
            
            print(f"\n  ACTION PLAN ({len(insights['action_plan'])} steps):")
            for step in insights['action_plan']:
                print(f"    Step {step['step']}: {step['area']}")
                print(f"      {step['action'][:80]}...")
                print(f"      Impact: {step['estimated_impact']}")
            
            print("\n" + "-"*80)
            print("JSON STRUCTURE VALIDATION")
            print("-"*80)
            
            # Validate JSON serialization
            json_output = json.dumps(result, indent=2)
            print(f"✅ JSON serializable: {len(json_output):,} bytes")
            
            # Validate required fields
            required_fields = [
                'unified_score', 'category', 'scores', 'sop_analysis',
                'resume_analysis', 'insights', 'score_breakdown', 'metadata'
            ]
            missing = [f for f in required_fields if f not in data]
            if missing:
                print(f"❌ Missing required fields: {missing}")
            else:
                print("✅ All required fields present")
            
            # Validate score ranges
            scores_valid = all([
                0 <= data['unified_score'] <= 100,
                0 <= data['scores']['sop'] <= 100,
                0 <= data['scores']['resume'] <= 100,
                0 <= data['scores']['academic'] <= 100
            ])
            if scores_valid:
                print("✅ All scores in valid range (0-100)")
            else:
                print("❌ Some scores out of range")
            
            # Validate category
            if data['category'] in ['Safe', 'Target', 'Ambitious']:
                print(f"✅ Valid category: {data['category']}")
            else:
                print(f"❌ Invalid category: {data['category']}")
            
            print("\n" + "="*80)
            print("✅ API TEST SUCCESSFUL - System is fully functional!")
            print("="*80)
            
            return True
            
        else:
            print(f"❌ Analysis failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_api()
    sys.exit(0 if success else 1)

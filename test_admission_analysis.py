"""
Test Script for Admission Readiness Analysis

Tests the complete pipeline with sample SOP and Resume text.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from admission_analysis.pipeline import AdmissionReadinessPipeline


# Sample SOP text
SAMPLE_SOP = """
My passion for artificial intelligence and machine learning began during my undergraduate 
studies at MIT, where I achieved a 3.9 GPA while majoring in Computer Science. I am 
determined to pursue a PhD in AI to advance the field of natural language processing 
and contribute to solving real-world problems.

Throughout my academic career, I have demonstrated strong research capabilities. I led 
a team of four students in developing a novel neural architecture for sentiment analysis, 
which achieved 95% accuracy and was published in AAAI 2023. This experience solidified 
my goal to become a research scientist specializing in NLP.

I am confident that my background in deep learning, combined with my proven track record 
of innovative research, makes me an excellent candidate for your program. My career 
objective is clear: I plan to establish myself as a leading researcher in AI ethics 
and safety, focusing on creating transparent and interpretable machine learning systems.

I am particularly excited about Professor Smith's work on transformer models and would 
be honored to contribute to her research group. My skills in PyTorch, TensorFlow, and 
my experience with large-scale datasets will enable me to make immediate contributions 
to ongoing projects.
"""

# Sample Resume text
SAMPLE_RESUME = """
EDUCATION
Massachusetts Institute of Technology (MIT)
Bachelor of Science in Computer Science, GPA: 3.9/4.0
Graduation: May 2023

EXPERIENCE

Research Assistant | MIT CSAIL | Jan 2022 - Present
• Led a team of 4 researchers in developing novel neural architectures for NLP
• Achieved 95% accuracy improvement over baseline models through innovative attention mechanisms
• Published 2 papers in top-tier conferences (AAAI, NeurIPS)
• Managed $50,000 research grant and coordinated with 3 industry partners

Machine Learning Engineer Intern | Google Brain | Summer 2022
• Developed and deployed transformer-based models serving 10M+ users
• Optimized inference pipeline, reducing latency by 40% and costs by $200K annually
• Collaborated with cross-functional teams of 15+ engineers
• Implemented A/B testing framework affecting 5M daily active users

Software Engineering Intern | Meta AI | Summer 2021
• Built scalable data processing pipeline handling 100TB+ of training data
• Improved model training efficiency by 35% through advanced optimization techniques
• Contributed to open-source PyTorch library with 500+ GitHub stars

PROJECTS

Sentiment Analysis Framework (2023)
• Designed end-to-end NLP pipeline processing 1M+ documents
• Achieved state-of-the-art performance with 92% F1 score
• Open-sourced on GitHub with 1,200+ stars and 50+ contributors

AI Ethics Research (2022)
• Investigated bias in large language models affecting 100K+ users
• Developed mitigation strategies reducing bias by 60%
• Presented findings at 3 international conferences

SKILLS
Programming: Python, C++, Java, JavaScript
Frameworks: PyTorch, TensorFlow, scikit-learn, Hugging Face
Tools: Git, Docker, Kubernetes, AWS, GCP
Research: Machine Learning, NLP, Deep Learning, Computer Vision

ACHIEVEMENTS
• Published 3 papers in top-tier AI conferences
• Won MIT Outstanding Research Award 2023
• Recipient of Google AI Research Grant ($25,000)
• 1st place in Kaggle NLP competition (2,500+ participants)
"""


def main():
    print("=" * 80)
    print("ADMISSION READINESS ANALYSIS - TEST SCRIPT")
    print("=" * 80)
    print()
    
    # Initialize pipeline
    print("🚀 Initializing pipeline...")
    pipeline = AdmissionReadinessPipeline()
    
    # Health check
    print("\n🏥 Running health check...")
    health = pipeline.health_check()
    print(f"Pipeline Status: {health['pipeline']}")
    print("Components:")
    for component, status in health['components'].items():
        print(f"  - {component}: {status}")
    
    # Run analysis
    print("\n" + "=" * 80)
    print("📊 Running Analysis with Sample Data")
    print("=" * 80)
    
    result = pipeline.analyze(
        # Text inputs
        sop_text=SAMPLE_SOP,
        resume_text=SAMPLE_RESUME,
        
        # Academic data
        gpa=3.9,
        gpa_scale=4.0,
        gre_verbal=168,
        gre_quant=170,
        toefl=115,
        
        # Additional data
        target_countries=["USA", "UK", "Canada"],
        program_type="graduate"
    )
    
    # Display results
    if result["success"]:
        data = result["data"]
        
        print("\n" + "=" * 80)
        print("✅ ANALYSIS RESULTS")
        print("=" * 80)
        
        print(f"\n🎯 UNIFIED ADMISSION READINESS SCORE: {data['unified_score']:.1f}/100")
        print(f"📊 Category: {data['category']}")
        print(f"📝 Description: {data['category_description']}")
        
        print("\n📈 COMPONENT SCORES:")
        print(f"  • SOP Score: {data['scores']['sop']:.1f}/100")
        print(f"  • Resume Score: {data['scores']['resume']:.1f}/100")
        print(f"  • Academic Score: {data['scores']['academic']:.1f}/100")
        
        print("\n🧠 SOP ANALYSIS:")
        sop = data['sop_analysis']
        print(f"  • Motivation: {sop['motivation']:.1f}/100")
        print(f"  • Goal Clarity: {sop['goal_clarity']:.1f}/100")
        print(f"  • Confidence: {sop['confidence']:.1f}/100")
        print(f"  • Positivity: {sop['positivity']:.1f}/100")
        print(f"  • Overall Tone: {sop['overall_tone']}")
        
        print("\n📝 RESUME ANALYSIS:")
        resume = data['resume_analysis']
        print(f"  • Overall Score: {resume['overall_score']:.1f}/100")
        print(f"  • Action Verbs Found: {resume['action_verbs']}")
        print(f"  • Impact Words: {resume['impact_words']}")
        print(f"  • Quantifications: {resume['quantifications']}")
        print(f"  • Tone: {resume['tone']}")
        
        print("\n💪 STRENGTHS:")
        for i, strength in enumerate(data['insights']['strengths'][:5], 1):
            print(f"  {i}. {strength}")
        
        print("\n🔧 IMPROVEMENT AREAS:")
        for i, improvement in enumerate(data['insights']['improvements'][:3], 1):
            imp = improvement
            print(f"  {i}. {imp['area']} (Priority: {imp['priority']})")
            print(f"     → {imp['action']}")
        
        print("\n📋 ACTION PLAN:")
        for step in data['insights']['action_plan']:
            print(f"  Step {step['step']}: {step['area']}")
            print(f"    • Priority: {step['priority']}")
            print(f"    • Action: {step['action']}")
            print(f"    • Expected Impact: {step['estimated_impact']}")
            print()
        
        print("\n🌍 VISA ADJUSTMENTS:")
        visa = data['visa_adjustment']
        if 'countries' in visa:
            for country, details in visa['countries'].items():
                print(f"  • {country}: {details['adjusted_score']:.1f} (factor: {details['factor']:.2f}, change: {details['change']:+.1f})")
        
        print("\n" + "=" * 80)
        print("✅ TEST COMPLETED SUCCESSFULLY")
        print("=" * 80)
        
    else:
        print("\n❌ ANALYSIS FAILED")
        print(f"Error: {result['error']}")
        print(f"Error Type: {result.get('error_type', 'Unknown')}")


if __name__ == "__main__":
    main()

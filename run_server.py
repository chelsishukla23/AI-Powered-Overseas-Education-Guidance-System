import sys
import os

# Change to project directory
os.chdir(r"C:\Users\CLEON\OneDrive\Desktop\FYP")

# Add to path
sys.path.insert(0, os.getcwd())

# Start server
import uvicorn

if __name__ == "__main__":
    print("=" * 70)
    print("🎓 University Recommendation System")
    print("=" * 70)
    print("Starting server with all three models:")
    print("  ✅ Graduate Recommendations (GRE-based)")
    print("  ✅ Undergraduate Recommendations (SAT-based)")
    print("  ✅ AI Chatbot (RAG-powered)")
    print("=" * 70)
    print()
    
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

"""
Quick Start Script for University Chatbot

This script helps you get started quickly by:
1. Checking dependencies
2. Building knowledge base
3. Starting the server

Usage:
    python quickstart.py
"""

import sys
import subprocess
import os
from pathlib import Path

def print_header(text):
    """Print formatted header."""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")

def check_python_version():
    """Check if Python version is adequate."""
    print_header("Checking Python Version")
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ ERROR: Python 3.8 or higher required!")
        sys.exit(1)
    
    print("✅ Python version OK")
    return True

def check_dependencies():
    """Check if required packages are installed."""
    print_header("Checking Dependencies")
    
    required = [
        'fastapi',
        'uvicorn',
        'openai',
        'sentence_transformers',
        'faiss',
        'numpy',
        'pydantic',
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        install = input("\nInstall missing packages? (y/n): ").lower().strip()
        
        if install == 'y':
            print("\nInstalling dependencies...")
            subprocess.run([
                sys.executable, '-m', 'pip', 'install', '-r', 
                'backend/requirements.txt'
            ])
            print("✅ Dependencies installed")
        else:
            print("❌ Cannot continue without dependencies")
            sys.exit(1)
    else:
        print("\n✅ All dependencies installed")
    
    return True

def check_env_file():
    """Check if .env file exists."""
    print_header("Checking Configuration")
    
    env_path = Path('.env')
    env_example = Path('.env.example')
    
    if not env_path.exists():
        if env_example.exists():
            print("⚠️  .env file not found")
            create = input("Create .env from .env.example? (y/n): ").lower().strip()
            
            if create == 'y':
                with open(env_example, 'r') as f:
                    content = f.read()
                with open(env_path, 'w') as f:
                    f.write(content)
                print("✅ Created .env file")
                print("\n💡 Edit .env to add your OPENAI_API_KEY (optional)")
            else:
                print("⚠️  Continuing without .env (will use local mode)")
        else:
            print("⚠️  No .env.example found, continuing without configuration")
    else:
        print("✅ .env file exists")
    
    # Check OpenAI key
    openai_key = os.getenv('OPENAI_API_KEY')
    if openai_key:
        print("✅ OpenAI API key configured")
    else:
        print("⚠️  OpenAI API key not set (will use local fallback)")
    
    return True

def check_data_files():
    """Check if required data files exist."""
    print_header("Checking Data Files")
    
    files = [
        'data/programs.csv',
        'WebScraped_data/csv/Processed_data.csv',
    ]
    
    all_exist = True
    for filepath in files:
        path = Path(filepath)
        if path.exists():
            print(f"✅ {filepath}")
        else:
            print(f"⚠️  {filepath} - Missing (will be handled by knowledge_builder)")
            all_exist = False
    
    if all_exist:
        print("\n✅ All data files present")
    else:
        print("\n⚠️  Some data files missing, but that's OK")
    
    return True

def build_knowledge_base():
    """Build the knowledge base."""
    print_header("Building Knowledge Base")
    
    index_path = Path('backend/chatbot/index/faiss.index')
    
    if index_path.exists():
        print("⚠️  Knowledge base already exists")
        rebuild = input("Rebuild from scratch? (y/n): ").lower().strip()
        
        if rebuild != 'y':
            print("✅ Using existing knowledge base")
            return True
        
        flag = '--rebuild'
    else:
        flag = '--build'
    
    print(f"\n📚 Building knowledge base (this may take 2-5 minutes)...")
    print("⏳ Please wait...\n")
    
    try:
        result = subprocess.run([
            sys.executable,
            'backend/chatbot/knowledge_builder.py',
            flag
        ], check=True)
        
        print("\n✅ Knowledge base built successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error building knowledge base: {e}")
        return False

def start_server():
    """Start the FastAPI server."""
    print_header("Starting Server")
    
    print("🚀 Starting FastAPI server...")
    print("📡 Server will be available at: http://localhost:8000")
    print("📖 API documentation: http://localhost:8000/docs")
    print("💬 Chat API: http://localhost:8000/chat")
    print("\n⏹️  Press Ctrl+C to stop the server\n")
    
    try:
        subprocess.run([
            sys.executable, '-m', 'uvicorn',
            'backend.main:app',
            '--reload',
            '--port', '8000'
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        return False
    
    return True

def show_menu():
    """Show interactive menu."""
    print_header("University Chatbot - Quick Start")
    
    print("What would you like to do?\n")
    print("1. 🔧 Setup & Check Everything")
    print("2. 📚 Build Knowledge Base Only")
    print("3. 🚀 Start Server (skip checks)")
    print("4. 🧪 Run Tests")
    print("5. ❌ Exit")
    
    choice = input("\nEnter your choice (1-5): ").strip()
    return choice

def run_tests():
    """Run test suite."""
    print_header("Running Tests")
    
    print("🧪 Running unit tests...\n")
    
    try:
        subprocess.run([
            sys.executable, '-m', 'pytest',
            'backend/chatbot/tests/',
            '-v'
        ])
        print("\n✅ Tests completed")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Some tests failed: {e}")
    except FileNotFoundError:
        print("❌ pytest not installed. Install with: pip install pytest")

def full_setup():
    """Run full setup process."""
    steps = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Configuration", check_env_file),
        ("Data Files", check_data_files),
        ("Knowledge Base", build_knowledge_base),
    ]
    
    for step_name, step_func in steps:
        if not step_func():
            print(f"\n❌ Setup failed at: {step_name}")
            return False
    
    print_header("Setup Complete!")
    print("✅ All checks passed")
    print("✅ Knowledge base built")
    print("\n🎉 You're ready to start the server!")
    
    start = input("\nStart server now? (y/n): ").lower().strip()
    if start == 'y':
        start_server()
    else:
        print("\n💡 Run 'python quickstart.py' and choose option 3 to start later")
    
    return True

def main():
    """Main entry point."""
    os.chdir(Path(__file__).parent)
    
    while True:
        choice = show_menu()
        
        if choice == '1':
            full_setup()
            break
        elif choice == '2':
            build_knowledge_base()
        elif choice == '3':
            start_server()
            break
        elif choice == '4':
            run_tests()
        elif choice == '5':
            print("\n👋 Goodbye!")
            break
        else:
            print("\n❌ Invalid choice, please try again")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)

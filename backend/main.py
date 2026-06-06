"""
FastAPI Main Application

University Recommendation System with AI-Powered Chatbot

To run:
    uvicorn backend.main:app --reload --port 8000

API Documentation:
    http://localhost:8000/docs
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import logging

# Import chat, recommendation, and admission routes
from routes import chat, recommendations, admission

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="University Recommendation System API",
    description="AI-powered university guidance and recommendation system with chatbot",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware - allow frontend to access API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev server
        "http://localhost:5173",  # Vite dev server
        "http://localhost:5000",  # Flask server
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include chat router
app.include_router(
    chat.router,
    prefix="/chat",
    tags=["chatbot"]
)

# Include recommendation router
app.include_router(
    recommendations.router,
    tags=["recommendations"]
)

# Include admission analysis router
app.include_router(
    admission.router,
    prefix="/admission",
    tags=["admission-analysis"]
)

# Mount static files
static_path = Path(__file__).parent.parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")
    logger.info(f"📁 Static files mounted from: {static_path}")


@app.get("/", response_class=HTMLResponse)
async def root():
    """API root endpoint - Welcome page"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>University Recommendation System API</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }
            .container {
                background: white;
                border-radius: 20px;
                padding: 40px;
                max-width: 800px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            }
            h1 {
                color: #333;
                margin-bottom: 10px;
                font-size: 2.5rem;
            }
            .version {
                color: #667eea;
                font-weight: 600;
                margin-bottom: 20px;
            }
            .description {
                color: #666;
                line-height: 1.6;
                margin-bottom: 30px;
            }
            .features {
                background: #f8f9fa;
                padding: 20px;
                border-radius: 10px;
                margin-bottom: 30px;
            }
            .features h2 {
                color: #333;
                margin-bottom: 15px;
                font-size: 1.3rem;
            }
            .features ul {
                list-style: none;
            }
            .features li {
                padding: 8px 0;
                color: #555;
            }
            .features li:before {
                content: "✓ ";
                color: #667eea;
                font-weight: bold;
                margin-right: 8px;
            }
            .endpoints {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-top: 20px;
            }
            .endpoint-card {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 10px;
                text-decoration: none;
                transition: transform 0.3s ease, box-shadow 0.3s ease;
                display: block;
            }
            .endpoint-card:hover {
                transform: translateY(-5px);
                box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
            }
            .endpoint-card h3 {
                font-size: 1.2rem;
                margin-bottom: 8px;
            }
            .endpoint-card p {
                font-size: 0.9rem;
                opacity: 0.9;
            }
            .status {
                display: inline-block;
                background: #d4edda;
                color: #155724;
                padding: 5px 15px;
                border-radius: 20px;
                font-weight: 600;
                margin-top: 20px;
            }
            .footer {
                text-align: center;
                margin-top: 30px;
                color: #999;
                font-size: 0.9rem;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎓 University Recommendation System</h1>
            <p class="version">Version 2.0.0 - AI-Powered</p>
            
            <p class="description">
                A comprehensive web application that helps students find suitable universities 
                for undergraduate and graduate programs, enhanced with an intelligent AI chatbot 
                for personalized guidance.
            </p>

            <div class="features">
                <h2>✨ Features</h2>
                <ul>
                    <li>University recommendations (undergraduate & graduate)</li>
                    <li>AI-powered chatbot with RAG (Retrieval-Augmented Generation)</li>
                    <li>Natural language Q&A about universities and admissions</li>
                    <li>Source citations and confidence scoring</li>
                    <li>Session-based conversation management</li>
                </ul>
            </div>

            <h2 style="margin-bottom: 15px; color: #333;">🚀 Quick Access</h2>
            <div class="endpoints">
                <a href="/chatbot" class="endpoint-card">
                    <h3>🤖 AI Chatbot</h3>
                    <p>Ask questions about universities</p>
                </a>
                <a href="/undergraduate" class="endpoint-card">
                    <h3>🎓 Undergraduate</h3>
                    <p>Find undergraduate universities</p>
                </a>
                <a href="/graduate" class="endpoint-card">
                    <h3>🎓 Graduate</h3>
                    <p>Find graduate programs</p>
                </a>
                <a href="/docs" class="endpoint-card">
                    <h3>📖 API Docs</h3>
                    <p>Interactive API documentation</p>
                </a>
            </div>

            <div class="status">✅ API Operational</div>

            <div class="footer">
                <p>Built with FastAPI • Powered by OpenAI & FAISS</p>
                <p style="margin-top: 5px;">⚠️ Educational purposes only. Verify information with official sources.</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html_content


@app.get("/health")
async def health_check():
    """System health check"""
    return {
        "status": "healthy",
        "api": "operational",
        "chatbot": "/chat/health"
    }


@app.get("/main", response_class=HTMLResponse)
async def main_page():
    """Main selection page"""
    return await root()


@app.get("/undergraduate", response_class=HTMLResponse)
async def undergraduate_page():
    """Undergraduate university recommendation page"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Undergraduate University Recommendations</title>
        <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css" integrity="sha384-PsH8R72JQ3SOdhVi3uxftmaW6Vc51MKb0q5P2rRUpPvrszuE4W1povHYgTpBfshb" crossorigin="anonymous">
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .navbar {
                margin-bottom: 30px;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
            .jumbotron {
                background: white;
                border-radius: 15px;
                padding: 40px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            }
            .form-group {
                margin-bottom: 20px;
            }
            input[type="text"] {
                width: 100%;
                padding: 10px;
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                font-size: 16px;
                transition: border-color 0.3s;
            }
            input[type="text"]:focus {
                outline: none;
                border-color: #667eea;
            }
            .btn-primary {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border: none;
                padding: 12px 40px;
                font-size: 18px;
                border-radius: 25px;
                transition: transform 0.3s, box-shadow 0.3s;
            }
            .btn-primary:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
            }
        </style>
    </head>
    <body>
        <div class="container">
            <nav class="navbar navbar-expand-md navbar-dark bg-dark">
                <h3 class="navbar-brand">University Recommendation System</h3>
                <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarsExample05">
                    <span class="navbar-toggler-icon"></span>
                </button>
                <div class="collapse navbar-collapse" id="navbarsExample05">
                    <ul class="navbar-nav mr-auto">
                        <li class="nav-item">
                            <a class="nav-link" href="/">Home</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/chatbot">AI Chatbot</a>
                        </li>
                        <li class="nav-item active">
                            <a class="nav-link" href="/undergraduate">Undergraduate <span class="sr-only">(current)</span></a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/graduate">Graduate</a>
                        </li>
                    </ul>
                </div>
            </nav>
        </div>

        <div class="container">
            <div class="jumbotron">
                <h3>🎓 Undergraduate Universities</h3>
                <h4>Please Enter Your SAT Score and Maximum Tuition Budget</h4>
                <p class="lead"></p>
                <form action="/undergraduatealgo" method="get">
                    <div class="form-group">
                        <label><strong>SAT Score:</strong></label>
                        <input type="text" name="sat" placeholder="Enter your SAT score (e.g., 1400)" required>
                    </div>
                    <div class="form-group">
                        <label><strong>Maximum Tuition Fees (USD):</strong></label>
                        <input type="text" name="tution" placeholder="Enter maximum tuition (e.g., 50000)" required>
                    </div>
                    <button type="submit" class="btn btn-primary btn-lg">Get Recommendations</button>
                </form>
            </div>
        </div>

        <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js"></script>
        <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js"></script>
    </body>
    </html>
    """
    return html_content


@app.get("/graduate", response_class=HTMLResponse)
async def graduate_page():
    """Graduate university recommendation page"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Graduate University Recommendations</title>
        <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css" integrity="sha384-PsH8R72JQ3SOdhVi3uxftmaW6Vc51MKb0q5P2rRUpPvrszuE4W1povHYgTpBfshb" crossorigin="anonymous">
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .navbar {
                margin-bottom: 30px;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
            .jumbotron {
                background: white;
                border-radius: 15px;
                padding: 40px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            }
            .form-group {
                margin-bottom: 20px;
            }
            input[type="text"] {
                width: 100%;
                padding: 10px;
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                font-size: 16px;
                transition: border-color 0.3s;
            }
            input[type="text"]:focus {
                outline: none;
                border-color: #667eea;
            }
            .btn-primary {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border: none;
                padding: 12px 40px;
                font-size: 18px;
                border-radius: 25px;
                transition: transform 0.3s, box-shadow 0.3s;
            }
            .btn-primary:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
            }
        </style>
    </head>
    <body>
        <div class="container">
            <nav class="navbar navbar-expand-md navbar-dark bg-dark">
                <h3 class="navbar-brand">University Recommendation System</h3>
                <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarsExample05">
                    <span class="navbar-toggler-icon"></span>
                </button>
                <div class="collapse navbar-collapse" id="navbarsExample05">
                    <ul class="navbar-nav mr-auto">
                        <li class="nav-item">
                            <a class="nav-link" href="/">Home</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/chatbot">AI Chatbot</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/undergraduate">Undergraduate</a>
                        </li>
                        <li class="nav-item active">
                            <a class="nav-link" href="/graduate">Graduate <span class="sr-only">(current)</span></a>
                        </li>
                    </ul>
                </div>
            </nav>
        </div>

        <div class="container">
            <div class="jumbotron">
                <h3>🎓 Graduate Universities</h3>
                <h4>Please Enter Your GRE Scores and GPA</h4>
                <p class="lead"></p>
                <form action="/graduatealgo" method="get">
                    <div class="form-group">
                        <label><strong>GRE Verbal Score:</strong></label>
                        <input type="text" name="greV" placeholder="Enter GRE Verbal (130-170)" required>
                    </div>
                    <div class="form-group">
                        <label><strong>GRE Quantitative Score:</strong></label>
                        <input type="text" name="greQ" placeholder="Enter GRE Quantitative (130-170)" required>
                    </div>
                    <div class="form-group">
                        <label><strong>GRE Analytical Writing Score:</strong></label>
                        <input type="text" name="greA" placeholder="Enter GRE Writing (0-6)" required>
                    </div>
                    <div class="form-group">
                        <label><strong>Cumulative Undergraduate GPA:</strong></label>
                        <input type="text" name="cgpa" placeholder="Enter GPA (0-4.0)" required>
                    </div>
                    <button type="submit" class="btn btn-primary btn-lg">Get Recommendations</button>
                </form>
            </div>
        </div>

        <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js"></script>
        <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js"></script>
    </body>
    </html>
    """
    return html_content


@app.get("/admission", response_class=HTMLResponse)
async def admission_page():
    """Admission readiness analysis page"""
    static_path = Path(__file__).parent.parent / "static" / "admission.html"
    if static_path.exists():
        return static_path.read_text(encoding='utf-8')
    else:
        return HTMLResponse(
            content="<h1>Admission Analysis Page Not Found</h1>",
            status_code=404
        )


@app.get("/chatbot", response_class=HTMLResponse)
async def chatbot_page():
    """Interactive AI chatbot page"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI University Guidance Chatbot</title>
        <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0-beta.2/css/bootstrap.min.css">
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .navbar {
                margin-bottom: 20px;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
            .chat-container {
                background: white;
                border-radius: 15px;
                padding: 0;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
                max-width: 900px;
                margin: 0 auto;
                height: 600px;
                display: flex;
                flex-direction: column;
            }
            .chat-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 15px 15px 0 0;
                text-align: center;
            }
            .chat-messages {
                flex: 1;
                padding: 20px;
                overflow-y: auto;
                background: #f8f9fa;
            }
            .message {
                margin-bottom: 15px;
                display: flex;
                align-items: flex-start;
            }
            .message.user {
                flex-direction: row-reverse;
            }
            .message-content {
                max-width: 70%;
                padding: 12px 18px;
                border-radius: 18px;
                word-wrap: break-word;
            }
            .message.bot .message-content {
                background: white;
                border: 2px solid #e0e0e0;
                margin-left: 10px;
            }
            .message.user .message-content {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                margin-right: 10px;
            }
            .message-avatar {
                width: 36px;
                height: 36px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 20px;
                flex-shrink: 0;
            }
            .message.bot .message-avatar {
                background: #667eea;
                color: white;
            }
            .message.user .message-avatar {
                background: #764ba2;
                color: white;
            }
            .chat-input-area {
                padding: 20px;
                background: white;
                border-radius: 0 0 15px 15px;
                border-top: 2px solid #e0e0e0;
            }
            .input-group {
                display: flex;
                gap: 10px;
            }
            #userInput {
                flex: 1;
                padding: 12px 18px;
                border: 2px solid #e0e0e0;
                border-radius: 25px;
                font-size: 16px;
                outline: none;
            }
            #userInput:focus {
                border-color: #667eea;
            }
            #sendButton {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                padding: 12px 30px;
                border-radius: 25px;
                font-weight: 600;
                cursor: pointer;
                transition: transform 0.2s;
            }
            #sendButton:hover:not(:disabled) {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
            }
            #sendButton:disabled {
                opacity: 0.6;
                cursor: not-allowed;
            }
            .typing-indicator {
                display: none;
                align-items: center;
                padding: 10px;
            }
            .typing-indicator.active {
                display: flex;
            }
            .typing-dot {
                width: 8px;
                height: 8px;
                background: #667eea;
                border-radius: 50%;
                margin: 0 3px;
                animation: typing 1.4s infinite;
            }
            .typing-dot:nth-child(2) {
                animation-delay: 0.2s;
            }
            .typing-dot:nth-child(3) {
                animation-delay: 0.4s;
            }
            @keyframes typing {
                0%, 60%, 100% {
                    transform: translateY(0);
                }
                30% {
                    transform: translateY(-10px);
                }
            }
            .suggestion-chips {
                display: flex;
                flex-wrap: wrap;
                gap: 8px;
                margin-top: 10px;
            }
            .chip {
                background: #f0f0f0;
                padding: 8px 15px;
                border-radius: 20px;
                font-size: 14px;
                cursor: pointer;
                border: 1px solid #e0e0e0;
                transition: all 0.2s;
            }
            .chip:hover {
                background: #667eea;
                color: white;
                border-color: #667eea;
            }
            .sources {
                margin-top: 10px;
                padding: 10px;
                background: #f8f9fa;
                border-radius: 8px;
                font-size: 12px;
                color: #666;
            }
            .source-item {
                margin: 5px 0;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <nav class="navbar navbar-expand-md navbar-dark bg-dark">
                <h3 class="navbar-brand">University Recommendation System</h3>
                <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarsExample05">
                    <span class="navbar-toggler-icon"></span>
                </button>
                <div class="collapse navbar-collapse" id="navbarsExample05">
                    <ul class="navbar-nav mr-auto">
                        <li class="nav-item">
                            <a class="nav-link" href="/">Home</a>
                        </li>
                        <li class="nav-item active">
                            <a class="nav-link" href="/chatbot">AI Chatbot <span class="sr-only">(current)</span></a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/undergraduate">Undergraduate</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/graduate">Graduate</a>
                        </li>
                    </ul>
                </div>
            </nav>
        </div>

        <div class="container">
            <div class="chat-container">
                <div class="chat-header">
                    <h3>🤖 AI University Guidance Assistant</h3>
                    <p style="margin: 5px 0 0 0; opacity: 0.9; font-size: 14px;">Ask me anything about universities, programs, and admissions!</p>
                </div>
                
                <div class="chat-messages" id="chatMessages">
                    <div class="message bot">
                        <div class="message-avatar">🤖</div>
                        <div>
                            <div class="message-content">
                                👋 Hello! I'm your AI university guidance assistant. I can help you with:
                                <br><br>
                                • Finding universities that match your profile<br>
                                • Information about programs and admissions<br>
                                • GRE/SAT requirements and tips<br>
                                • Application deadlines and processes<br>
                                <br>
                                What would you like to know?
                            </div>
                            <div class="suggestion-chips">
                                <div class="chip" onclick="sendSuggestion('What are the top universities for Computer Science?')">Top CS universities</div>
                                <div class="chip" onclick="sendSuggestion('What GRE score do I need for MIT?')">GRE requirements</div>
                                <div class="chip" onclick="sendSuggestion('Tell me about scholarships for international students')">Scholarships</div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="typing-indicator" id="typingIndicator">
                    <div class="message-avatar">🤖</div>
                    <div style="margin-left: 10px; display: flex;">
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                    </div>
                </div>

                <div class="chat-input-area">
                    <div class="input-group">
                        <input type="text" id="userInput" placeholder="Type your question here..." onkeypress="handleKeyPress(event)">
                        <button id="sendButton" onclick="sendMessage()">Send</button>
                    </div>
                </div>
            </div>
        </div>

        <script>
            let sessionId = null;

            async function initializeChat() {
                try {
                    const response = await fetch('http://localhost:8000/chat/start', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({})
                    });
                    const data = await response.json();
                    sessionId = data.session_id;
                    console.log('Chat session initialized:', sessionId);
                } catch (error) {
                    console.error('Failed to initialize chat:', error);
                    addBotMessage('⚠️ Failed to connect to chat service. Please make sure the server is running on port 8000.');
                }
            }

            function handleKeyPress(event) {
                if (event.key === 'Enter' && !event.shiftKey) {
                    event.preventDefault();
                    sendMessage();
                }
            }

            function sendSuggestion(text) {
                document.getElementById('userInput').value = text;
                sendMessage();
            }

            async function sendMessage() {
                const input = document.getElementById('userInput');
                const message = input.value.trim();
                
                if (!message) return;
                
                if (!sessionId) {
                    await initializeChat();
                    if (!sessionId) return;
                }

                // Add user message to chat
                addUserMessage(message);
                input.value = '';

                // Show typing indicator
                const typingIndicator = document.getElementById('typingIndicator');
                typingIndicator.classList.add('active');

                // Disable send button
                const sendButton = document.getElementById('sendButton');
                sendButton.disabled = true;

                try {
                    const response = await fetch('http://localhost:8000/chat/message', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            session_id: sessionId,
                            message: message
                        })
                    });

                    console.log('Response status:', response.status);
                    const data = await response.json();
                    console.log('Response data:', data);
                    
                    // Hide typing indicator
                    typingIndicator.classList.remove('active');
                    sendButton.disabled = false;

                    // Check for HTTP error
                    if (!response.ok) {
                        console.error('HTTP error:', response.status, data);
                        if (data.detail) {
                            addBotMessage('⚠️ Error: ' + data.detail);
                        } else {
                            addBotMessage('⚠️ Server error. Please try again.');
                        }
                        return;
                    }

                    // Add bot response - API returns 'reply' field
                    if (data.reply) {
                        addBotMessage(data.reply, data.sources, data.suggestions);
                    } else if (data.response) {
                        // Fallback for 'response' field
                        addBotMessage(data.response, data.sources, data.suggestions);
                    } else {
                        console.error('No reply field in response:', data);
                        addBotMessage('Sorry, I encountered an error processing your request.');
                    }

                } catch (error) {
                    console.error('Error sending message:', error);
                    typingIndicator.classList.remove('active');
                    sendButton.disabled = false;
                    addBotMessage('⚠️ Connection error. Please check if the server is running.');
                }
            }

            function addUserMessage(message) {
                const messagesDiv = document.getElementById('chatMessages');
                const messageDiv = document.createElement('div');
                messageDiv.className = 'message user';
                messageDiv.innerHTML = `
                    <div class="message-avatar">👤</div>
                    <div class="message-content">${escapeHtml(message)}</div>
                `;
                messagesDiv.appendChild(messageDiv);
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            }

            function addBotMessage(message, sources = null, suggestions = null) {
                const messagesDiv = document.getElementById('chatMessages');
                const messageDiv = document.createElement('div');
                messageDiv.className = 'message bot';
                
                let sourcesHtml = '';
                if (sources && sources.length > 0) {
                    sourcesHtml = '<div class="sources"><strong>📚 Sources:</strong><br>';
                    sources.forEach((source, idx) => {
                        const excerpt = source.excerpt || source.text || 'No excerpt available';
                        const displayText = excerpt.length > 100 ? excerpt.substring(0, 100) + '...' : excerpt;
                        sourcesHtml += `<div class="source-item">${idx + 1}. ${escapeHtml(displayText)}</div>`;
                    });
                    sourcesHtml += '</div>';
                }

                let suggestionsHtml = '';
                if (suggestions && suggestions.length > 0) {
                    suggestionsHtml = '<div class="suggestion-chips">';
                    suggestions.forEach(suggestion => {
                        suggestionsHtml += `<div class="chip" onclick="sendSuggestion('${escapeHtml(suggestion)}')">${escapeHtml(suggestion)}</div>`;
                    });
                    suggestionsHtml += '</div>';
                }
                
                messageDiv.innerHTML = `
                    <div class="message-avatar">🤖</div>
                    <div>
                        <div class="message-content">${escapeHtml(message)}</div>
                        ${sourcesHtml}
                        ${suggestionsHtml}
                    </div>
                `;
                messagesDiv.appendChild(messageDiv);
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            }

            function escapeHtml(text) {
                const div = document.createElement('div');
                div.textContent = text;
                return div.innerHTML;
            }

            // Initialize chat on page load
            window.addEventListener('load', initializeChat);
        </script>

        <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js"></script>
        <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js"></script>
    </body>
    </html>
    """
    return html_content


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("=" * 70)
    logger.info("🚀 Starting University Recommendation System API")
    logger.info("=" * 70)
    logger.info("📚 Chatbot API available at: /chat")
    logger.info("📖 API Documentation: /docs")
    logger.info("🏥 Health Check: /health")
    logger.info("=" * 70)


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("👋 Shutting down University Recommendation System API")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

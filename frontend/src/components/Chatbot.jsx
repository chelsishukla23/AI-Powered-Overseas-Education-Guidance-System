/**
 * Chatbot Component
 * 
 * Full-featured chat UI for university guidance chatbot.
 * 
 * Features:
 * - Send/receive messages
 * - Display source citations
 * - Show typing indicator
 * - Quick-reply suggestions
 * - Reset conversation
 * - Confidence level display
 */

import React, { useState, useEffect, useRef } from 'react';
import { startSession, sendMessage, resetSession } from '../services/chatService';
import './Chatbot.css';

const Chatbot = ({ userProfile }) => {
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [suggestions, setSuggestions] = useState([]);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Initialize session on mount
  useEffect(() => {
    initializeSession();
  }, []);

  const initializeSession = async () => {
    try {
      const newSessionId = await startSession({
        userId: userProfile?.userId,
        userProfile: userProfile,
      });
      setSessionId(newSessionId);
      
      // Add welcome message
      setMessages([
        {
          role: 'assistant',
          content: '👋 Hello! I\'m your AI university guidance assistant. I can help you with:\n\n• University recommendations based on your profile\n• Admission requirements and statistics\n• Application process and timeline\n• Scholarships and funding opportunities\n• Visa requirements and procedures\n\nWhat would you like to know?',
          timestamp: new Date(),
        },
      ]);
      
      setSuggestions([
        'What GPA do I need for top universities?',
        'Tell me about universities in Canada',
        'How do I improve my application profile?',
      ]);
    } catch (err) {
      setError('Failed to initialize chat. Please refresh the page.');
      console.error(err);
    }
  };

  const handleSendMessage = async (messageText = null) => {
    const textToSend = messageText || inputMessage.trim();
    
    if (!textToSend) return;
    if (!sessionId) {
      setError('Session not initialized. Please refresh the page.');
      return;
    }

    // Add user message to UI
    const userMessage = {
      role: 'user',
      content: textToSend,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);
    setError(null);

    try {
      // Send to API
      const response = await sendMessage(sessionId, textToSend, userProfile);
      
      // Add assistant response
      const assistantMessage = {
        role: 'assistant',
        content: response.reply,
        sources: response.sources || [],
        confidence: response.confidence,
        timestamp: new Date(),
      };
      
      setMessages((prev) => [...prev, assistantMessage]);
      setSuggestions(response.suggestions || []);
      
    } catch (err) {
      setError(err.message);
      
      // Add error message
      const errorMessage = {
        role: 'assistant',
        content: '❌ Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date(),
        isError: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
      
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = async () => {
    if (!sessionId) return;
    
    if (!window.confirm('Are you sure you want to reset the conversation? This will clear all message history.')) {
      return;
    }

    try {
      await resetSession(sessionId);
      setMessages([]);
      setSuggestions([]);
      initializeSession();
    } catch (err) {
      setError('Failed to reset conversation.');
      console.error(err);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleSuggestionClick = (suggestion) => {
    handleSendMessage(suggestion);
  };

  const renderMessage = (msg, index) => {
    const isUser = msg.role === 'user';
    const isError = msg.isError;

    return (
      <div key={index} className={`message-wrapper ${isUser ? 'user' : 'assistant'}`}>
        <div className="message-avatar">
          {isUser ? '👤' : '🤖'}
        </div>
        
        <div className={`message-content ${isError ? 'error' : ''}`}>
          <div className="message-text">
            {msg.content.split('\n').map((line, i) => (
              <p key={i}>{line}</p>
            ))}
          </div>
          
          {msg.confidence && (
            <div className={`confidence-badge ${msg.confidence.toLowerCase()}`}>
              Confidence: {msg.confidence}
            </div>
          )}
          
          {msg.sources && msg.sources.length > 0 && (
            <div className="message-sources">
              <div className="sources-header">📚 Sources:</div>
              {msg.sources.map((source, idx) => (
                <div key={idx} className="source-item">
                  <div className="source-name">{source.source}</div>
                  <div className="source-excerpt">{source.excerpt}</div>
                  {source.url && (
                    <a 
                      href={source.url} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="source-link"
                    >
                      View Details →
                    </a>
                  )}
                  {source.university && (
                    <div className="source-meta">
                      🏫 {source.university}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
          
          <div className="message-timestamp">
            {msg.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="chatbot-container">
      <div className="chatbot-header">
        <h2>🎓 University Guidance Assistant</h2>
        <button onClick={handleReset} className="reset-button" title="Reset conversation">
          🔄 Reset
        </button>
      </div>

      {error && (
        <div className="error-banner">
          ⚠️ {error}
          <button onClick={() => setError(null)} className="close-error">×</button>
        </div>
      )}

      <div className="messages-container">
        {messages.map((msg, idx) => renderMessage(msg, idx))}
        
        {isLoading && (
          <div className="message-wrapper assistant">
            <div className="message-avatar">🤖</div>
            <div className="message-content typing">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {suggestions.length > 0 && !isLoading && (
        <div className="suggestions-container">
          <div className="suggestions-label">💡 Suggestions:</div>
          <div className="suggestions-buttons">
            {suggestions.map((suggestion, idx) => (
              <button
                key={idx}
                onClick={() => handleSuggestionClick(suggestion)}
                className="suggestion-button"
              >
                {suggestion}
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="input-container">
        <textarea
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask me anything about universities, admissions, or applications..."
          className="message-input"
          rows="2"
          disabled={isLoading}
        />
        <button
          onClick={() => handleSendMessage()}
          disabled={!inputMessage.trim() || isLoading}
          className="send-button"
        >
          {isLoading ? '⏳' : '📤'} Send
        </button>
      </div>

      <div className="chatbot-footer">
        <small>⚠️ This advice is informational only. Verify with official university sources.</small>
      </div>
    </div>
  );
};

export default Chatbot;

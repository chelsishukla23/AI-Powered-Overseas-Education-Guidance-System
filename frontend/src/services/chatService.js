/**
 * Chat Service - API Client for Chatbot
 * 
 * Provides functions to interact with the chat API backend.
 * 
 * Usage:
 *   import { startSession, sendMessage } from './services/chatService';
 *   
 *   const sessionId = await startSession({ gpa: 3.5 });
 *   const response = await sendMessage(sessionId, "Tell me about MIT");
 */

import axios from 'axios';

// API Base URL
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const CHAT_API_URL = `${API_BASE_URL}/chat`;

// Axios instance with defaults
const chatApi = axios.create({
  baseURL: CHAT_API_URL,
  timeout: 30000, // 30 seconds
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
chatApi.interceptors.request.use(
  (config) => {
    console.log(`[Chat API] ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('[Chat API] Request error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
chatApi.interceptors.response.use(
  (response) => {
    console.log(`[Chat API] Response:`, response.status);
    return response;
  },
  (error) => {
    console.error('[Chat API] Response error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

/**
 * Start a new chat session
 * 
 * @param {Object} options - Session options
 * @param {string} options.userId - Optional user ID
 * @param {Object} options.userProfile - Optional user profile (GPA, GRE, etc.)
 * @returns {Promise<string>} Session ID
 */
export const startSession = async ({ userId, userProfile } = {}) => {
  try {
    const response = await chatApi.post('/start', {
      user_id: userId,
      user_profile: userProfile,
    });
    
    return response.data.session_id;
  } catch (error) {
    console.error('Failed to start session:', error);
    throw new Error('Failed to create chat session. Please try again.');
  }
};

/**
 * Send a message and get response
 * 
 * @param {string} sessionId - Session identifier
 * @param {string} message - User message
 * @param {Object} userProfile - Optional user profile context
 * @returns {Promise<Object>} Response with reply, sources, confidence
 */
export const sendMessage = async (sessionId, message, userProfile = null) => {
  try {
    const response = await chatApi.post('/message', {
      session_id: sessionId,
      message: message,
      user_profile: userProfile,
    });
    
    return response.data;
  } catch (error) {
    console.error('Failed to send message:', error);
    
    if (error.response?.status === 400) {
      throw new Error('Invalid message. Please check your input.');
    } else if (error.response?.status === 404) {
      throw new Error('Session not found. Please start a new conversation.');
    } else if (error.response?.status === 429) {
      throw new Error('Too many requests. Please wait a moment.');
    } else {
      throw new Error('Failed to send message. Please try again.');
    }
  }
};

/**
 * Reset conversation history
 * 
 * @param {string} sessionId - Session identifier
 * @returns {Promise<Object>} Reset confirmation
 */
export const resetSession = async (sessionId) => {
  try {
    const response = await chatApi.post('/reset', {
      session_id: sessionId,
    });
    
    return response.data;
  } catch (error) {
    console.error('Failed to reset session:', error);
    throw new Error('Failed to reset conversation. Please try again.');
  }
};

/**
 * Get conversation history
 * 
 * @param {string} sessionId - Session identifier
 * @returns {Promise<Object>} History with messages and session info
 */
export const getHistory = async (sessionId) => {
  try {
    const response = await chatApi.get(`/history/${sessionId}`);
    return response.data;
  } catch (error) {
    console.error('Failed to get history:', error);
    throw new Error('Failed to load conversation history.');
  }
};

/**
 * Delete a session
 * 
 * @param {string} sessionId - Session identifier
 * @returns {Promise<Object>} Deletion confirmation
 */
export const deleteSession = async (sessionId) => {
  try {
    const response = await chatApi.delete(`/session/${sessionId}`);
    return response.data;
  } catch (error) {
    console.error('Failed to delete session:', error);
    throw new Error('Failed to delete session.');
  }
};

/**
 * Check chatbot health
 * 
 * @returns {Promise<Object>} Health status
 */
export const checkHealth = async () => {
  try {
    const response = await chatApi.get('/health');
    return response.data;
  } catch (error) {
    console.error('Failed to check health:', error);
    throw new Error('Failed to check system health.');
  }
};

/**
 * Get chat API information
 * 
 * @returns {Promise<Object>} API info
 */
export const getChatInfo = async () => {
  try {
    const response = await chatApi.get('/');
    return response.data;
  } catch (error) {
    console.error('Failed to get chat info:', error);
    throw new Error('Failed to get API information.');
  }
};

export default {
  startSession,
  sendMessage,
  resetSession,
  getHistory,
  deleteSession,
  checkHealth,
  getChatInfo,
};

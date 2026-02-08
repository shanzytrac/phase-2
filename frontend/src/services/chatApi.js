// frontend/src/services/chatApi.js
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8001';

// Create an axios instance with default configurations
const apiClient = axios.create({
  baseURL: API_BASE_URL,
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    config.headers['Content-Type'] = 'application/json';
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors globally
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Error:', error);
    if (error.response?.status === 401) {
      // Token might be expired or invalid
      localStorage.removeItem('token');
      window.location.href = '/login'; // Redirect to login if needed
    }
    return Promise.reject(error);
  }
);

export const chatApi = {
  // Send a message to the chat API
  sendMessage: async (message, conversationId = null) => {
    try {
      const response = await apiClient.post('/chat/conversation', { message, conversation_id: conversationId });
      return response.data;
    } catch (error) {
      console.error('Error sending message:', error);
      throw error;
    }
  },

  // Get conversation history
  getConversationHistory: async (conversationId) => {
    try {
      const response = await apiClient.get(`/chat/conversation/${conversationId}`);
      return response.data;
    } catch (error) {
      console.error('Error getting conversation history:', error);
      throw error;
    }
  }
};
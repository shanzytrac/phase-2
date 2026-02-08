// frontend/src/services/authService.js
// Mock authentication service for testing purposes
// In a real application, this would call the backend authentication API

export const authService = {
  // Mock login function
  login: async (email, password) => {
    // In a real application, this would call the backend API
    // For now, we'll simulate a successful login and return a mock token
    const mockToken = 'mock.jwt.token.for.testing.purposes';
    localStorage.setItem('token', mockToken);
    return { access_token: mockToken, token_type: 'bearer' };
  },

  // Mock registration function
  register: async (email, password) => {
    // In a real application, this would call the backend API
    // For now, we'll simulate a successful registration
    return { id: 1, email };
  },

  // Logout function
  logout: () => {
    localStorage.removeItem('token');
  },

  // Get current user token
  getToken: () => {
    return localStorage.getItem('token');
  },

  // Check if user is authenticated
  isAuthenticated: () => {
    const token = localStorage.getItem('token');
    return !!token; // Convert to boolean
  }
};
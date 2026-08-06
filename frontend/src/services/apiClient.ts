import axios from 'axios';
import { DetectionResponse, SystemHealth } from '../types/detection';

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token if needed
apiClient.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const detectionApi = {
  detect: async (imageFile: File): Promise<DetectionResponse> => {
    const formData = new FormData();
    formData.append('image', imageFile);
    
    const response = await apiClient.post('/api/v1/detect', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },

  getHealth: async (): Promise<SystemHealth> => {
    const response = await apiClient.get('/api/v1/health');
    return response.data;
  },
};

export default apiClient;
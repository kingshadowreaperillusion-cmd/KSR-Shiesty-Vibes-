import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Create axios instance with base URL
const axiosInstance = axios.create({
  baseURL: BACKEND_URL
});

// Setup axios interceptor for auth token
const setupAxios = () => {
  // Apply interceptors to both global axios and instance
  const applyInterceptors = (axiosObj) => {
    axiosObj.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    axiosObj.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401 || error.response?.status === 403) {
          // Invalid or expired token - clear and redirect to login
          localStorage.removeItem('token');
          localStorage.removeItem('user');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  };
  
  applyInterceptors(axios);
  applyInterceptors(axiosInstance);
};

setupAxios();

// Auth API
export const authAPI = {
  register: async (username, password) => {
    const response = await axios.post(`${API}/auth/register`, { username, password });
    return response.data;
  },
  login: async (username, password) => {
    const response = await axios.post(`${API}/auth/login`, { username, password });
    return response.data;
  },
  getMe: async () => {
    const response = await axios.get(`${API}/auth/me`);
    return response.data;
  }
};

// Projects API
export const projectsAPI = {
  getAll: async () => {
    const response = await axios.get(`${API}/projects`);
    // API returns array directly, not { projects: [...] }
    return Array.isArray(response.data) ? response.data : (response.data.projects || []);
  },
  getById: async (id) => {
    const response = await axios.get(`${API}/projects/${id}`);
    return response.data;
  },
  create: async (projectData) => {
    const response = await axios.post(`${API}/projects`, projectData);
    return response.data;
  },
  update: async (id, projectData) => {
    const response = await axios.put(`${API}/projects/${id}`, projectData);
    return response.data;
  },
  delete: async (id) => {
    const response = await axios.delete(`${API}/projects/${id}`);
    return response.data;
  },
  share: async (id) => {
    const response = await axios.post(`${API}/projects/${id}/share`);
    return response.data;
  },
  getShared: async (token) => {
    const response = await axios.get(`${API}/projects/share/${token}`);
    return response.data;
  }
};

// Files API
export const filesAPI = {
  create: async (projectId, fileData) => {
    const response = await axios.post(`${API}/projects/${projectId}/files`, fileData);
    return response.data;
  },
  update: async (projectId, fileId, fileData) => {
    const response = await axios.put(`${API}/projects/${projectId}/files/${fileId}`, fileData);
    return response.data;
  },
  delete: async (projectId, fileId) => {
    const response = await axios.delete(`${API}/projects/${projectId}/files/${fileId}`);
    return response.data;
  }
};

// Code Execution API
export const executeAPI = {
  run: async (language, code, stdin = null) => {
    const response = await axios.post(`${API}/execute`, { language, code, stdin });
    return response.data;
  }
};

// AI API - Using new AI Team endpoints
export const aiAPI = {
  chat: async (aiType, message, codeContext = null, language = 'javascript') => {
    const response = await axios.post(`${API}/ai/chat`, { 
      ai_type: aiType, 
      message: message, 
      code_context: codeContext, 
      language: language 
    });
    return response.data;
  },
  getPersonalities: async () => {
    const response = await axios.get(`${API}/ai/personalities`);
    return response.data;
  }
};

// Settings API
export const settingsAPI = {
  get: async () => {
    const response = await axios.get(`${API}/settings`);
    return response.data;
  },
  update: async (settings) => {
    const response = await axios.put(`${API}/settings`, settings);
    return response.data;
  }
};

// Export axios instance for direct API calls (used by AdvancedAgentPanel)
export { axiosInstance as api };

export default {
  auth: authAPI,
  projects: projectsAPI,
  files: filesAPI,
  execute: executeAPI,
  ai: aiAPI,
  settings: settingsAPI
};
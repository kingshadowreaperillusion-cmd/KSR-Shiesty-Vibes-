import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Setup axios interceptor for auth token
const setupAxios = () => {
  axios.interceptors.request.use(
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

  axios.interceptors.response.use(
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
    return response.data.projects;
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

// AI API
export const aiAPI = {
  chat: async (provider, messages, code = null, language = null) => {
    const response = await axios.post(`${API}/ai/chat`, { provider, messages, code, language });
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

export default {
  auth: authAPI,
  projects: projectsAPI,
  files: filesAPI,
  execute: executeAPI,
  ai: aiAPI,
  settings: settingsAPI
};
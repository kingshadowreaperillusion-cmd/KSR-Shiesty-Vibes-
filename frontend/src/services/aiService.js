/**
 * AI Service for KSR Shiesty Vibes IDE
 * Phase 3 & 4: Model Pool Management & Intelligence Layer
 * Connects to the AI Team backend endpoints
 */

import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Helper to get auth headers
const getAuthHeaders = () => {
  const token = localStorage.getItem('token');
  return token ? { Authorization: `Bearer ${token}` } : {};
};

// AI Team personalities
export const AI_TEAM = {
  dooski: {
    name: 'Dooski_ai',
    icon: '🤖',
    role: 'Agent',
    color: 'from-blue-500 to-cyan-500',
    tagline: 'Fast code implementation',
    description: 'Gets things done. Action-oriented.',
    specialization: ['code_generation', 'bug_fixing', 'optimization']
  },
  drewski: {
    name: 'Drewski_ai',
    icon: '🎓',
    role: 'Assistant',
    color: 'from-green-500 to-emerald-500',
    tagline: 'Learning & explanations',
    description: 'Patient educator. Clear explanations.',
    specialization: ['explanation', 'teaching', 'documentation']
  },
  king: {
    name: 'King Shadow Reaper',
    icon: '👑',
    role: 'Architect',
    color: 'from-purple-500 to-pink-500',
    tagline: 'Architecture & strategic planning',
    description: 'Strategic mastermind. Big picture focus.',
    specialization: ['architecture', 'design', 'planning', 'strategy']
  },
  emperor: {
    name: 'Emperor Reaperus Prime',
    icon: '💀',
    role: 'Supreme Orchestrator',
    color: 'from-red-900 to-slate-900',
    tagline: 'Commands all specialists',
    description: 'Supreme authority. Ultimate coordination.',
    specialization: ['orchestration', 'complex_problems', 'multi_disciplinary']
  },
  auto: {
    name: 'Smart Routing',
    icon: '🧠',
    role: 'Auto-Select',
    color: 'from-amber-500 to-orange-500',
    tagline: 'AI picks the best agent',
    description: 'Analyzes your request and routes to the best agent.',
    specialization: ['all']
  }
};

// Specialist team under Emperor
export const SPECIALISTS = {
  drewfilmedit: {
    name: 'Drewfilmedit',
    icon: '🎬',
    role: 'Visual & Media Expert',
    specialty: 'UI/UX, CSS, animations'
  },
  drewshibesty: {
    name: 'Drew Shiesty',
    icon: '🛡️',
    role: 'Security & Performance',
    specialty: 'Security audits, optimization'
  }
};

/**
 * Send a message to an AI team member
 * Phase 3: Supports 'auto' for smart routing
 * Phase 4: Includes session tracking and user context
 */
export const sendAIMessage = async (aiType, message, codeContext = null, language = 'javascript', sessionId = null) => {
  try {
    const response = await axios.post(`${API}/ai/chat`, {
      ai_type: aiType,
      message: message,
      code_context: codeContext,
      language: language,
      session_id: sessionId
    }, { headers: getAuthHeaders() });
    return response.data;
  } catch (error) {
    console.error('AI chat error:', error);
    throw error;
  }
};

/**
 * Phase 3: Get smart routing suggestion
 */
export const getSmartRouting = async (message, codeContext = null) => {
  try {
    const response = await axios.post(`${API}/ai/smart-route`, {
      ai_type: 'auto',
      message: message,
      code_context: codeContext
    }, { headers: getAuthHeaders() });
    return response.data;
  } catch (error) {
    console.error('Smart routing error:', error);
    return null;
  }
};

/**
 * Phase 3: Get AI team configuration (model pools, specialists)
 */
export const getTeamConfig = async () => {
  try {
    const response = await axios.get(`${API}/ai/team-config`, { headers: getAuthHeaders() });
    return response.data;
  } catch (error) {
    console.error('Team config error:', error);
    return null;
  }
};

/**
 * Phase 4: Get user's AI usage analytics
 */
export const getUserAnalytics = async () => {
  try {
    const response = await axios.get(`${API}/ai/user-analytics`, { headers: getAuthHeaders() });
    return response.data;
  } catch (error) {
    console.error('User analytics error:', error);
    return null;
  }
};

/**
 * Phase 4: Update user preferences
 */
export const updateUserPreferences = async (preferences) => {
  try {
    const response = await axios.post(`${API}/ai/preferences`, preferences, { headers: getAuthHeaders() });
    return response.data;
  } catch (error) {
    console.error('Update preferences error:', error);
    return null;
  }
};

/**
 * Phase 4: Get user preferences
 */
export const getUserPreferences = async () => {
  try {
    const response = await axios.get(`${API}/ai/preferences`, { headers: getAuthHeaders() });
    return response.data;
  } catch (error) {
    console.error('Get preferences error:', error);
    return null;
  }
};

/**
 * Phase 4: Get agent performance statistics
 */
export const getAgentStats = async () => {
  try {
    const response = await axios.get(`${API}/ai/agent-stats`, { headers: getAuthHeaders() });
    return response.data;
  } catch (error) {
    console.error('Agent stats error:', error);
    return null;
  }
};

/**
 * Get AI personalities from backend
 */
export const getAIPersonalities = async () => {
  try {
    const response = await axios.get(`${API}/ai/personalities`, { headers: getAuthHeaders() });
    return response.data;
  } catch (error) {
    console.error('Failed to fetch AI personalities:', error);
    return { success: false, personalities: AI_TEAM };
  }
};

/**
 * Get project templates
 */
export const getTemplates = async () => {
  try {
    const response = await axios.get(`${API}/templates`, { headers: getAuthHeaders() });
    return response.data;
  } catch (error) {
    console.error('Failed to fetch templates:', error);
    return { success: false, templates: {} };
  }
};

/**
 * Create project from template
 */
export const createFromTemplate = async (templateId, name, description = '') => {
  try {
    const response = await axios.post(`${API}/projects/from-template`, {
      template_id: templateId,
      name: name,
      description: description
    }, { headers: getAuthHeaders() });
    return response.data;
  } catch (error) {
    console.error('Failed to create from template:', error);
    throw error;
  }
};

/**
 * File management functions
 */
export const filesAPI = {
  create: async (projectId, fileName, content = '') => {
    const response = await axios.post(`${API}/projects/${projectId}/files/create`, {
      name: fileName,
      type: 'file',
      content: content
    }, { headers: getAuthHeaders() });
    return response.data;
  },
  
  rename: async (projectId, fileId, newName) => {
    const response = await axios.put(`${API}/projects/${projectId}/files/${fileId}/rename`, {
      name: newName
    }, { headers: getAuthHeaders() });
    return response.data;
  },
  
  delete: async (projectId, fileId) => {
    const response = await axios.delete(`${API}/projects/${projectId}/files/${fileId}/remove`, { headers: getAuthHeaders() });
    return response.data;
  }
};

export default {
  sendAIMessage,
  getSmartRouting,
  getTeamConfig,
  getUserAnalytics,
  updateUserPreferences,
  getUserPreferences,
  getAgentStats,
  getAIPersonalities,
  getTemplates,
  createFromTemplate,
  filesAPI,
  AI_TEAM,
  SPECIALISTS
};

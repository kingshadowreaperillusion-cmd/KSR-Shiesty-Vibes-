/**
 * Leviathan AI Court System Client
 * KSR Shiesty Vibes IDE Integration
 */

class LeviathanClient {
  constructor(apiToken, baseUrl) {
    this.apiToken = apiToken;
    this.baseUrl = baseUrl;
  }

  async assist(code, language, task, context = '') {
    try {
      const res = await fetch(`${this.baseUrl}/api/ide/assist`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${this.apiToken}`
        },
        body: JSON.stringify({ code, language, task, context })
      });

      if (res.status === 429) {
        const data = await res.json();
        throw new Error(`Rate limited: ${data.error}. Retry in ${data.retryAfter}s`);
      }

      if (!res.ok) {
        const error = await res.json();
        throw new Error(error.error || 'AI assistance failed');
      }

      return res.json();
    } catch (error) {
      console.error('Leviathan API error:', error);
      throw error;
    }
  }

  review(code, language, context) {
    return this.assist(code, language, 'review', context);
  }

  debug(code, language, context) {
    return this.assist(code, language, 'debug', context);
  }

  optimize(code, language, context) {
    return this.assist(code, language, 'optimize', context);
  }

  explain(code, language, context) {
    return this.assist(code, language, 'explain', context);
  }

  research(code, language, context) {
    return this.assist(code, language, 'research', context);
  }

  async getUsageStatus() {
    try {
      const res = await fetch(`${this.baseUrl}/api/usage/status`, {
        method: 'GET',
        credentials: 'include' // Include session cookie
      });

      if (!res.ok) {
        throw new Error('Failed to fetch usage status');
      }

      return res.json();
    } catch (error) {
      console.error('Usage status error:', error);
      throw error;
    }
  }
}

// AI Agents information
export const LEVIATHAN_AGENTS = {
  review: {
    name: 'Mindflayer & Flay',
    model: 'Claude',
    description: 'Code quality and best practices expert',
    icon: '🧠'
  },
  debug: {
    name: 'Lady Ada',
    model: 'GPT-4',
    description: 'Bug finder and logic error specialist',
    icon: '🔍'
  },
  optimize: {
    name: 'Code Genie',
    model: 'GPT-4',
    description: 'Performance optimization expert',
    icon: '⚡'
  },
  explain: {
    name: 'Merlin',
    model: 'Gemini',
    description: 'Learning and documentation specialist',
    icon: '📚'
  },
  research: {
    name: 'Quicksilver',
    model: 'Groq',
    description: 'Fast analysis and quick insights',
    icon: '💨'
  }
};

export default LeviathanClient;
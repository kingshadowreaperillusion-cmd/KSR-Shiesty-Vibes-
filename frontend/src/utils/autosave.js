/**
 * Auto-save utility for preserving user input across sessions
 * Saves to localStorage with timestamps
 */

const AUTOSAVE_PREFIX = 'ksr_autosave_';
const SAVE_INTERVAL = 2000; // Save every 2 seconds

export class AutoSaveManager {
  constructor(key, options = {}) {
    this.key = AUTOSAVE_PREFIX + key;
    this.saveInterval = options.saveInterval || SAVE_INTERVAL;
    this.debounceTimer = null;
  }

  /**
   * Save data to localStorage with timestamp
   */
  save(data) {
    try {
      const saveData = {
        data,
        timestamp: Date.now(),
        savedAt: new Date().toISOString()
      };
      localStorage.setItem(this.key, JSON.stringify(saveData));
      return true;
    } catch (error) {
      console.error('AutoSave error:', error);
      return false;
    }
  }

  /**
   * Debounced save - saves after user stops typing
   */
  debouncedSave(data) {
    clearTimeout(this.debounceTimer);
    this.debounceTimer = setTimeout(() => {
      this.save(data);
    }, this.saveInterval);
  }

  /**
   * Restore saved data
   */
  restore() {
    try {
      const saved = localStorage.getItem(this.key);
      if (!saved) return null;

      const { data, timestamp, savedAt } = JSON.parse(saved);
      
      // Check if save is older than 7 days
      const ageInDays = (Date.now() - timestamp) / (1000 * 60 * 60 * 24);
      if (ageInDays > 7) {
        this.clear();
        return null;
      }

      return { data, savedAt, ageInDays };
    } catch (error) {
      console.error('AutoSave restore error:', error);
      return null;
    }
  }

  /**
   * Clear saved data
   */
  clear() {
    try {
      localStorage.removeItem(this.key);
      return true;
    } catch (error) {
      console.error('AutoSave clear error:', error);
      return false;
    }
  }

  /**
   * Check if there's saved data
   */
  hasSaved() {
    return localStorage.getItem(this.key) !== null;
  }

  /**
   * Get all autosaved items
   */
  static getAllSaved() {
    const saved = [];
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key?.startsWith(AUTOSAVE_PREFIX)) {
        try {
          const data = JSON.parse(localStorage.getItem(key));
          saved.push({
            key: key.replace(AUTOSAVE_PREFIX, ''),
            ...data
          });
        } catch (e) {
          // Skip invalid entries
        }
      }
    }
    return saved.sort((a, b) => b.timestamp - a.timestamp);
  }

  /**
   * Clear all autosaved items
   */
  static clearAll() {
    const keys = [];
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key?.startsWith(AUTOSAVE_PREFIX)) {
        keys.push(key);
      }
    }
    keys.forEach(key => localStorage.removeItem(key));
    return keys.length;
  }
}

export default AutoSaveManager;
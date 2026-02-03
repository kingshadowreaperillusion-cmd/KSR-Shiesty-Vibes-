/**
 * Language utility functions for the IDE
 */

/**
 * Get Monaco editor language from project language
 */
export const getLanguageForMonaco = (lang) => {
  const languageMap = {
    javascript: 'javascript',
    python: 'python',
    html: 'html',
    java: 'java',
    cpp: 'cpp',
    go: 'go',
    rust: 'rust',
    c: 'c'
  };
  return languageMap[lang] || 'javascript';
};

/**
 * Get Monaco editor language from file extension
 */
export const getFileLanguage = (fileName) => {
  if (!fileName) return 'plaintext';
  
  const extensionMap = {
    '.js': 'javascript',
    '.jsx': 'javascript',
    '.ts': 'typescript',
    '.tsx': 'typescript',
    '.py': 'python',
    '.html': 'html',
    '.htm': 'html',
    '.css': 'css',
    '.scss': 'scss',
    '.sass': 'sass',
    '.less': 'less',
    '.java': 'java',
    '.cpp': 'cpp',
    '.cc': 'cpp',
    '.cxx': 'cpp',
    '.go': 'go',
    '.rs': 'rust',
    '.c': 'c',
    '.h': 'c',
    '.rb': 'ruby',
    '.php': 'php',
    '.swift': 'swift',
    '.kt': 'kotlin',
    '.kts': 'kotlin',
    '.r': 'r',
    '.R': 'r',
    '.sh': 'shell',
    '.bash': 'shell',
    '.zsh': 'shell',
    '.sql': 'sql',
    '.md': 'markdown',
    '.markdown': 'markdown',
    '.json': 'json',
    '.xml': 'xml',
    '.yaml': 'yaml',
    '.yml': 'yaml',
    '.toml': 'ini',
    '.ini': 'ini',
    '.cfg': 'ini',
    '.vue': 'vue',
    '.svelte': 'svelte',
  };

  const extension = fileName.substring(fileName.lastIndexOf('.'));
  return extensionMap[extension] || 'plaintext';
};

/**
 * Get file icon based on language/extension
 */
export const getFileIcon = (fileName) => {
  const language = getFileLanguage(fileName);
  
  const iconMap = {
    javascript: '📜',
    typescript: '📘',
    python: '🐍',
    html: '🌐',
    css: '🎨',
    java: '☕',
    cpp: '⚙️',
    go: '🔵',
    rust: '🦀',
    ruby: '💎',
    php: '🐘',
    swift: '🍎',
    kotlin: '🟣',
    shell: '🖥️',
    sql: '🗃️',
    markdown: '📝',
    json: '📋',
    yaml: '⚙️',
  };

  return iconMap[language] || '📄';
};

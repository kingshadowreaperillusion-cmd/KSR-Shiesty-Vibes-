// Mock data for Replit clone

export const mockProjects = [
  {
    id: '1',
    name: 'Todo App',
    language: 'javascript',
    description: 'A simple todo application',
    files: [
      {
        id: 'f1',
        name: 'index.js',
        type: 'file',
        content: `// Simple Todo App\nconsole.log('Todo App Started');\n\nconst todos = [];\n\nfunction addTodo(task) {\n  todos.push({ task, completed: false });\n  console.log('Added:', task);\n}\n\nfunction listTodos() {\n  console.log('Todos:', todos);\n}\n\naddTodo('Learn JavaScript');\naddTodo('Build projects');\nlistTodos();`
      },
      {
        id: 'f2',
        name: 'README.md',
        type: 'file',
        content: '# Todo App\n\nA simple todo application built with JavaScript.'
      }
    ],
    createdAt: '2025-01-15T10:00:00Z',
    updatedAt: '2025-01-15T12:00:00Z'
  },
  {
    id: '2',
    name: 'Python Calculator',
    language: 'python',
    description: 'Calculator in Python',
    files: [
      {
        id: 'f3',
        name: 'main.py',
        type: 'file',
        content: `# Simple Calculator\n\ndef add(a, b):\n    return a + b\n\ndef subtract(a, b):\n    return a - b\n\ndef multiply(a, b):\n    return a * b\n\ndef divide(a, b):\n    return a / b if b != 0 else 'Error: Division by zero'\n\nprint('Calculator Started')\nprint('5 + 3 =', add(5, 3))\nprint('10 - 4 =', subtract(10, 4))\nprint('6 * 7 =', multiply(6, 7))\nprint('15 / 3 =', divide(15, 3))`
      }
    ],
    createdAt: '2025-01-14T09:00:00Z',
    updatedAt: '2025-01-14T11:00:00Z'
  },
  {
    id: '3',
    name: 'Portfolio Website',
    language: 'html',
    description: 'Personal portfolio website',
    files: [
      {
        id: 'f4',
        name: 'index.html',
        type: 'file',
        content: `<!DOCTYPE html>\n<html lang="en">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>My Portfolio</title>\n    <link rel="stylesheet" href="style.css">\n</head>\n<body>\n    <header>\n        <h1>John Doe</h1>\n        <p>Full Stack Developer</p>\n    </header>\n    <main>\n        <section>\n            <h2>About Me</h2>\n            <p>I'm a passionate developer with experience in web technologies.</p>\n        </section>\n        <section>\n            <h2>Projects</h2>\n            <ul>\n                <li>Project 1</li>\n                <li>Project 2</li>\n                <li>Project 3</li>\n            </ul>\n        </section>\n    </main>\n    <script src="script.js"></script>\n</body>\n</html>`
      },
      {
        id: 'f5',
        name: 'style.css',
        type: 'file',
        content: `* {\n    margin: 0;\n    padding: 0;\n    box-sizing: border-box;\n}\n\nbody {\n    font-family: Arial, sans-serif;\n    line-height: 1.6;\n    padding: 20px;\n    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);\n    color: white;\n}\n\nheader {\n    text-align: center;\n    padding: 40px 0;\n}\n\nh1 {\n    font-size: 3em;\n    margin-bottom: 10px;\n}\n\nsection {\n    margin: 30px 0;\n    padding: 20px;\n    background: rgba(255, 255, 255, 0.1);\n    border-radius: 10px;\n}`
      },
      {
        id: 'f6',
        name: 'script.js',
        type: 'file',
        content: `console.log('Portfolio loaded successfully!');\n\n// Add smooth scrolling\ndocument.querySelectorAll('a[href^="#"]').forEach(anchor => {\n    anchor.addEventListener('click', function (e) {\n        e.preventDefault();\n        document.querySelector(this.getAttribute('href')).scrollIntoView({\n            behavior: 'smooth'\n        });\n    });\n});`
      }
    ],
    createdAt: '2025-01-13T08:00:00Z',
    updatedAt: '2025-01-15T14:00:00Z'
  }
];

export const mockLanguages = [
  // Core Web & App Development
  { id: 'javascript', name: 'JavaScript', extension: '.js', icon: '📜', category: 'Web' },
  { id: 'typescript', name: 'TypeScript', extension: '.ts', icon: '🔷', category: 'Web' },
  { id: 'html', name: 'HTML/CSS/JS', extension: '.html', icon: '🌐', category: 'Web' },
  
  // AI & Data Science
  { id: 'python', name: 'Python', extension: '.py', icon: '🐍', category: 'AI/Data' },
  { id: 'r', name: 'R', extension: '.r', icon: '📊', category: 'AI/Data' },
  
  // Systems & Performance
  { id: 'c', name: 'C', extension: '.c', icon: '©️', category: 'Systems' },
  { id: 'cpp', name: 'C++', extension: '.cpp', icon: '⚡', category: 'Systems' },
  { id: 'rust', name: 'Rust', extension: '.rs', icon: '🦀', category: 'Systems' },
  { id: 'go', name: 'Go', extension: '.go', icon: '🔵', category: 'Systems' },
  
  // Enterprise & Mobile
  { id: 'java', name: 'Java', extension: '.java', icon: '☕', category: 'Enterprise' },
  { id: 'kotlin', name: 'Kotlin', extension: '.kt', icon: '🟣', category: 'Mobile' },
  { id: 'swift', name: 'Swift', extension: '.swift', icon: '🍎', category: 'Mobile' },
  
  // Server & Scripting
  { id: 'ruby', name: 'Ruby', extension: '.rb', icon: '💎', category: 'Server' },
  { id: 'php', name: 'PHP', extension: '.php', icon: '🐘', category: 'Server' },
  { id: 'bash', name: 'Bash/Shell', extension: '.sh', icon: '🖥️', category: 'Scripting' },
  
  // Database
  { id: 'sql', name: 'SQL', extension: '.sql', icon: '🗄️', category: 'Database' },
  { id: 'postgresql', name: 'PostgreSQL', extension: '.sql', icon: '🐘', category: 'Database' }
];

export const mockAIProviders = [
  { id: 'openai', name: 'ChatGPT', model: 'gpt-4' },
  { id: 'claude', name: 'Claude', model: 'claude-3-opus' },
  { id: 'gemini', name: 'Google Gemini', model: 'gemini-pro' },
  { id: 'meta', name: 'Meta AI', model: 'llama-2' },
  { id: 'grok', name: 'Grok', model: 'grok-1' }
];

export const mockExecutionResult = {
  javascript: {
    output: 'Todo App Started\nAdded: Learn JavaScript\nAdded: Build projects\nTodos: [ { task: \'Learn JavaScript\', completed: false }, { task: \'Build projects\', completed: false } ]',
    error: null,
    exitCode: 0
  },
  python: {
    output: 'Calculator Started\n5 + 3 = 8\n10 - 4 = 6\n6 * 7 = 42\n15 / 3 = 5.0',
    error: null,
    exitCode: 0
  }
};

export const mockAIResponse = [
  {
    role: 'user',
    content: 'How can I optimize this code?'
  },
  {
    role: 'assistant',
    content: 'I can help you optimize this code. Here are some suggestions:\n\n1. Use const instead of let where possible\n2. Consider using array methods like map, filter, reduce\n3. Add error handling\n4. Use descriptive variable names\n\nWould you like me to show you specific improvements?'
  }
];
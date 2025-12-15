# KSR Shiesty Vibes IDE - Complete User Guide

## 🎯 Overview

KSR Shiesty Vibes IDE is a professional, cloud-based integrated development environment powered by the Leviathan AI Court System. Build, execute, and optimize code in 8 programming languages with intelligent AI assistance.

---

## 🚀 Getting Started

### Step 1: Create Your Account

1. Visit the IDE at your deployment URL
2. Click **"Sign up"** on the login page
3. Enter a username and password
4. Click **"Create Account"**

**Password Tip:** Use the eye icon (👁️) to view your password as you type.

### Step 2: Create Your First Project

1. On the dashboard, click **"Create Project"**
2. Fill in:
   - **Project Name**: Give it a descriptive name
   - **Language**: Choose from JavaScript, Python, HTML/CSS/JS, Java, C++, Go, Rust, or C
   - **Description**: Optional description of your project
3. Click **"Create Project"**
4. You'll be taken to the editor automatically

---

## 💻 Using the Code Editor

### Editor Features

**Monaco Editor** (Same engine as VS Code):
- ✅ Syntax highlighting for all languages
- ✅ Auto-completion
- ✅ Error detection
- ✅ Multi-cursor editing
- ✅ Code folding
- ✅ Minimap navigation

### Auto-Save

- **Every 2 seconds** your code is automatically saved
- Green "Saving..." indicator appears when saving
- All changes persist even if you close the tab

### File Management

**File Tree (Left Sidebar)**:
- Click any file to open it
- Hover over files to see edit/delete options
- Click **"+"** to add new files (coming in full version)

### Running Your Code

1. Write your code in the editor
2. Click the green **"Run"** button (top-right)
3. View output in the **Terminal** panel (bottom)
4. Execution happens on the server (not in your browser)

**Supported Languages & Execution**:
- JavaScript (Node.js)
- Python 3
- HTML/CSS/JS (Live Preview)
- Java (Compiled then executed)
- C++ (GCC compiler)
- C (GCC compiler)
- Go
- Rust

### Live Preview (HTML Projects)

1. For HTML/CSS/JS projects, click **"Preview"** button
2. See your website render in real-time
3. Preview updates when you click "Run"

---

## 🤖 AI Assistants - The Power Trio

KSR Shiesty Vibes IDE has **THREE** AI systems:

### 1. Leviathan AI Court System ⭐ (Recommended)

**What It Is:** Your external AI orchestration system with 5 specialized agents.

**The 5 Agents:**

1. **🧠 Mindflayer & Flay** (Claude)
   - **Task**: `review`
   - **Best For**: Code quality, best practices, security
   - **Use When**: You need code review or want to improve code quality

2. **🔍 Lady Ada** (GPT-4)
   - **Task**: `debug`
   - **Best For**: Finding bugs, logic errors
   - **Use When**: Your code isn't working and you need help

3. **⚡ Code Genie** (GPT-4)
   - **Task**: `optimize`
   - **Best For**: Performance improvements, refactoring
   - **Use When**: Code works but needs to be faster/better

4. **📚 Merlin** (Gemini)
   - **Task**: `explain`
   - **Best For**: Learning, understanding code, documentation
   - **Use When**: You need to understand how something works

5. **💨 Quicksilver** (Groq)
   - **Task**: `research`
   - **Best For**: Fast analysis, quick insights
   - **Use When**: You need rapid feedback or suggestions

**How to Setup Leviathan:**

1. Click **"Leviathan AI"** button in the editor
2. Go to **"⚙️ Configure"** tab
3. Enter your Leviathan details:
   - **Base URL**: Your Leviathan system URL (e.g., `https://your-domain.com`)
   - **API Token**: Your IDE_API_TOKEN
4. Click **"Connect to Leviathan"**

**How to Use Leviathan:**

1. Write some code in the editor
2. Click **"Leviathan AI"** button
3. Go to **"🤖 AI Assist"** tab
4. Select your task:
   - Need a code review? → Click **Mindflayer & Flay**
   - Bug in your code? → Click **Lady Ada**
   - Want optimization? → Click **Code Genie**
   - Need explanation? → Click **Merlin**
   - Quick analysis? → Click **Quicksilver**
5. (Optional) Add context: "Focus on security" or "This is production code"
6. Click **"Ask [Agent Name]"**
7. Wait for response (shows model, tokens used, detailed feedback)

**Response Includes:**
- Agent name and AI model used
- Token count
- Detailed analysis/suggestions
- Copy button to save response

**API Request Format** (for your reference):
```json
POST /api/ide/assist
Authorization: Bearer YOUR_IDE_API_TOKEN
{
  "code": "your code here",
  "language": "javascript",
  "task": "review|debug|optimize|explain|research",
  "context": "optional context"
}
```

**Rate Limits & Protection:**
- 10 requests per minute per user
- Circuit breaker protection
- Daily budget limits per provider
- Automatic retry suggestions

---

### 2. AI Agent (Built-in Mock)

**What It Is:** Built-in AI assistant for code generation (currently mock demo).

**How to Use:**

1. Click **"AI Agent"** button
2. **Input Tab**: Describe what you want
   - Example: "Create a function that validates email addresses"
   - Example: "Build a responsive navbar with dropdown menus"
3. Click **"Generate Code"**
4. **Thinking Tab**: Watch AI reasoning process (6 steps)
5. **Output Tab**: Get generated code
6. Actions:
   - **Copy**: Copy code to clipboard
   - **Insert**: Add code below current code
   - **Apply**: Replace all code with generated code

**Providers Available** (when you add API keys):
- OpenAI (GPT-4)
- Claude (Anthropic)
- Google Gemini
- Meta AI
- Grok

---

### 3. AI Chat Assistant

**What It Is:** Conversational AI for discussing your code.

**How to Use:**

1. Click **"Chat"** button
2. Quick actions:
   - **Explain Code**: Get explanation of your code
   - **Optimize**: Get optimization suggestions
   - **Debug**: Help find bugs
   - **Refactor**: Improve code structure
3. Or type your own question
4. Press Enter or click Send
5. Have a conversation about your code

**Provider Selection:** Choose from 5 AI providers in settings.

---

## 💾 Crash Protection & Drafts

### Auto-Save Drafts

**What Gets Saved:**
- All AI Agent prompts
- All Leviathan AI context
- Saves every 2 seconds as you type

**Visual Indicators:**
- Green "Draft saved" badge when active
- Toast notification on restore

**How It Works:**
1. Start typing in AI Agent or Leviathan
2. Automatically saves in background
3. If browser crashes or refreshes:
   - Reopens with prompt restored
   - Toast notification: "Restored your previous prompt"
   - Click "Clear" if you don't want it

### Drafts Manager

**Access:** Click **"Drafts"** button in editor header

**Features:**
- See all saved drafts with previews
- Shows when each was saved (e.g., "5 minutes ago")
- Restore any draft with one click
- Delete individual drafts
- Clear all drafts at once
- 7-day retention (auto-cleanup)

---

## 📦 Project Management

### Dashboard Features

**Search Projects:**
- Use search bar to filter by name or description
- Real-time filtering

**Project Cards Show:**
- Project name and language
- Description
- Last updated date
- Language icon

**Actions:**
- Click any project card to open in editor
- Hover to see edit/delete options (coming soon)

### Sharing Projects

1. Open a project in the editor
2. Click the **Share** button (📤 icon)
3. Link is automatically copied to clipboard
4. Share the link with anyone
5. They can view your project (read-only)

**Share Link Format:** `https://your-ide.com/share/[unique-token]`

---

## 👥 Meet the Team

**Team Banner** (Top of Dashboard):
- Click to see team dedication
- View all 5 AI agents
- See your legendary team artwork

**Floating Team Button:**
- Bottom-right corner (everywhere)
- Quick access to team info

---

## ⚙️ Settings & Configuration

### Account Settings

**Logout:**
- Click **"Logout"** button (top-right on dashboard)
- Clears all session data

**Clear Session** (Login Page):
- Having issues?
- Click "Having issues? Clear session"
- Clears corrupted data

### AI Configuration

**For Leviathan:**
- Configure in Leviathan AI panel → Configure tab
- Needs: Base URL + API Token

**For Other AI Providers:**
- Go to Settings (⚙️ icon)
- Add API keys for:
  - OpenAI
  - Claude (Anthropic)
  - Google Gemini
  - Meta AI
  - Grok

---

## 🎨 UI Tips

### Keyboard Shortcuts

**Monaco Editor** (same as VS Code):
- `Ctrl/Cmd + S`: Save (auto-saves anyway)
- `Ctrl/Cmd + F`: Find
- `Ctrl/Cmd + H`: Replace
- `Ctrl/Cmd + /`: Comment line
- `Alt + Up/Down`: Move line up/down
- `Alt + Shift + Up/Down`: Duplicate line

### Panel Management

**Right Panel** (Choose one at a time):
- Leviathan AI
- AI Agent
- Chat
- Preview (HTML projects only)

**Bottom Panel:**
- Terminal/Console
- Click Terminal button to show/hide

**Resizing:**
- Drag the dividers between panels
- Customizes your workspace

---

## 🔧 Troubleshooting

### "Invalid Date" on Projects
- Fixed in latest version
- Shows actual date or "Unknown"

### "403 Forbidden" Errors
- Your session expired
- Click "Clear session" on login page
- Or use Logout button
- Register/login again

### "Brain is not defined" Error
- Fixed in latest version
- Refresh your browser (Ctrl+F5)

### Code Won't Execute
- Check syntax errors (red underlines)
- Look at Terminal for error messages
- Try running simple code first: `console.log('test')`

### Leviathan Not Responding
- Check URL format: `https://domain.com` (no trailing slash)
- Verify API token is correct
- Check rate limits (10 req/min)
- Look for circuit breaker message

### AI Agent Stuck on "Thinking"
- Currently mock demo
- Will work when you add real API keys

### Lost My Prompt After Crash
- Check **Drafts** button
- Should auto-restore on reload
- Drafts kept for 7 days

---

## 📊 Technical Specs

### Supported Languages

| Language | Extension | Execution | Preview |
|----------|-----------|-----------|----------|
| JavaScript | .js | Node.js | ❌ |
| Python | .py | Python 3 | ❌ |
| HTML/CSS/JS | .html | Browser | ✅ |
| Java | .java | Compiled (javac) | ❌ |
| C++ | .cpp | GCC Compiler | ❌ |
| C | .c | GCC Compiler | ❌ |
| Go | .go | Go Runtime | ❌ |
| Rust | .rs | Rustc Compiler | ❌ |

### Execution Limits

- **Timeout**: 30 seconds per execution
- **Memory**: 512MB per process
- **Safe sandboxed execution**

### Storage

- **Projects**: Unlimited
- **Files per project**: Unlimited
- **File size**: No limit (be reasonable)
- **Database**: MongoDB (persistent)
- **Drafts**: 7-day retention

---

## 🚀 Advanced Features

### For Your 9-App Ecosystem

**JWT Token Sharing:**
- Same JWT_SECRET across all apps
- Login once, access all apps
- Token in localStorage or cookies

**Cross-App Navigation:**
- Share authentication seamlessly
- Single sign-on experience

### API Integration

**Leviathan Court System:**
```bash
# Example API call
curl -X POST https://your-domain.com/api/ide/assist \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "function test() { }",
    "language": "javascript",
    "task": "review",
    "context": "Check for security issues"
  }'
```

**Response:**
```json
{
  "success": true,
  "agent": "Mindflayer & Flay",
  "task": "review",
  "language": "javascript",
  "response": "Detailed analysis here...",
  "tokensUsed": 2013
}
```

---

## 📖 Best Practices

### For Code Review
1. Write your code first
2. Use **Mindflayer & Flay** (Leviathan review)
3. Add context: "This is production code"
4. Apply suggestions
5. Run again to verify

### For Debugging
1. Code not working?
2. Use **Lady Ada** (Leviathan debug)
3. Include error message in context
4. Follow suggestions step by step

### For Learning
1. Found interesting code?
2. Use **Merlin** (Leviathan explain)
3. Ask: "Explain this line by line"
4. Learn the concepts

### For Optimization
1. Code working but slow?
2. Use **Code Genie** (Leviathan optimize)
3. Context: "Focus on performance"
4. Implement suggestions
5. Measure improvement

---

## 🎓 Quick Start Examples

### Example 1: JavaScript Hello World
```javascript
console.log('Hello from KSR Shiesty Vibes!');
```
1. Create JavaScript project
2. Paste code
3. Click Run
4. See output in Terminal

### Example 2: Python Calculator
```python
def add(a, b):
    return a + b

result = add(5, 3)
print(f'Result: {result}')
```
1. Create Python project
2. Paste code
3. Click Run
4. Terminal shows: `Result: 8`

### Example 3: HTML Website
```html
<!DOCTYPE html>
<html>
<head>
    <title>My Site</title>
    <style>
        body { 
            background: linear-gradient(purple, blue);
            color: white;
            font-family: Arial;
            text-align: center;
            padding: 50px;
        }
    </style>
</head>
<body>
    <h1>KSR Shiesty Vibes</h1>
    <p>Welcome to my site!</p>
    <script>
        console.log('Site loaded!');
    </script>
</body>
</html>
```
1. Create HTML project
2. Paste code
3. Click Run
4. Click Preview
5. See live website!

---

## 💡 Pro Tips

1. **Use Leviathan for serious work** - It's your most powerful tool
2. **Different agents for different tasks** - Don't use debug for review
3. **Add context** - "This is for production" vs "Just learning"
4. **Check Drafts regularly** - Don't lose long prompts
5. **Share projects** - Collaborate with team
6. **Use Preview** - Test HTML changes instantly
7. **Check Terminal** - Errors show there
8. **Auto-save works** - Don't worry about losing code
9. **Logout properly** - Use button, not just close tab
10. **One AI panel at a time** - Focus on one task

---

## 🆘 Getting Help

### Common Questions

**Q: How do I add API keys?**
A: Settings → AI Providers → Add your keys

**Q: Leviathan not working?**
A: Check URL, token, and that your system is running

**Q: Lost my code?**
A: It's auto-saved! Refresh the page

**Q: Can't see Preview button?**
A: Only for HTML projects

**Q: Code won't run?**
A: Check Terminal for errors

**Q: Which AI agent for what?**
A: Review=Mindflayer, Debug=Ada, Optimize=Genie, Explain=Merlin, Quick=Quicksilver

---

## 🎉 You're Ready!

You now have everything you need to:
- ✅ Build projects in 8 languages
- ✅ Get AI assistance from 5 specialized agents
- ✅ Never lose work with auto-save & drafts
- ✅ Share projects with your team
- ✅ Execute code safely on the server
- ✅ Preview websites in real-time

**Welcome to KSR Shiesty Vibes IDE!** 🚀

---

*Built with the power of the Leviathan AI Court System*
*Dedicated to the legendary KSR team*
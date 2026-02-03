# KSR Shiesty Vibes IDE - Product Requirements Document

## Overview
A feature-rich, web-based IDE named "KSR Shiesty Vibes IDE" - a Replit-style coding environment with integrated AI assistants powered by GPT-4o.

## App Flow
```
Login → App Hub (Main Landing) → Build with AI / My Projects → Editor
```

## Core Features

### 1. IDE Core ✅
- **Monaco Editor** with syntax highlighting for 20+ languages
- **File Tree** with create, rename, delete operations
- **Live Preview** for HTML/CSS/JS projects
- **Terminal/Console** with code execution output
- **Project Templates** (React, Python, Game Canvas, HTML5, Node.js)

### 2. AI Team Integration ✅
- **Dooski_ai** 🤖 - Code Expert
- **Drewski_ai** 🎓 - Assistant
- **King Shadow Reaper** 👑 - Architect
- **Emperor Reaperus Prime** 💀 - Supreme Orchestrator

### 3. Advanced Autonomous Agent (Pro Agent) ✅ COMPLETE
**Multi-Phase Workflow:**
- Discovery - Analyze user intent
- Clarification - Ask detailed questions (skippable)
- Architecture - Design system with tech stack
- Planning - Create execution steps
- Confirmation - User approval
- Execution - Create project and all files automatically
- Complete - Navigate to editor with new project

**Key Features:**
- Creates projects via API
- Creates all files automatically
- Stores session in localStorage for continuity
- onComplete callback navigates to editor

### 4. App Hub / Marketplace ✅
- Main landing page after login
- "Build with AI" button opens agent panel
- "My Projects" button navigates to projects
- App categories with search
- Payment integrations: Stripe, PayPal (LIVE), Coinbase

### 5. Security System ✅
- JWT authentication with session validation
- Brute-force protection (5 attempts = 15min lockout)
- IP banning with MongoDB persistence
- Content security (XSS/SQLi detection)

### 6. GitHub Integration ✅
- Connect with personal access token
- List repositories
- Import repos as projects
- Push changes to GitHub (two-way sync)

### 7. UI Features ✅
- **OmniUI** - AI-assisted UI customization
- **Split Screen Collab** - N64-style collaboration UI
- **Project Timeline** - Visualize project history
- **Command Box** (Ctrl+K) - Quick command center

## Completed Work (Feb 2026)

### Session Accomplishments
1. ✅ Fixed autonomous agent workflow - creates projects and files
2. ✅ Changed app flow: Login → App Hub → Agent/Projects
3. ✅ Added Build with AI button to App Hub header
4. ✅ Added My Projects button and user info/logout
5. ✅ Fixed File model with default type field
6. ✅ Fixed security middleware for code endpoints
7. ✅ Fixed api.post bug in AdvancedAgentPanel
8. ✅ Added data-testid attributes for testing

### Test Results
- **iteration_7.json**: 14/14 backend tests passed (100%)
- **iteration_8.json**: 14/14 backend tests passed (100%)
- All agent workflow phases verified working

## Tech Stack
- **Frontend**: React, Monaco Editor, TailwindCSS, Shadcn/UI
- **Backend**: FastAPI, Motor (async MongoDB)
- **Database**: MongoDB
- **AI**: GPT-4o via emergentintegrations
- **Payments**: Stripe, PayPal (LIVE)

## Known Issues
- **Coinbase**: 401 Unauthorized - user needs to verify API key
- **PayPal**: Using LIVE credentials - handle with care
- **Rate Limiting**: 60 second cooldown between rapid logins

## Credentials
- **Test User**: kingshadowreaper / KSR2024!
- **GitHub Token**: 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

## Upcoming / Future Tasks
- Full live collaboration with WebSocket
- Voice integration
- Biometric login (Iris scanning)
- Gamification (ranks, achievements)
- Leviathan OS plugin hub expansion

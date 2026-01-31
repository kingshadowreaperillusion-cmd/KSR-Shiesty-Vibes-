# KSR Shiesty Vibes IDE - Product Requirements Document

## Overview
A feature-rich, web-based IDE named "KSR Shiesty Vibes IDE" - a Replit-style coding environment with integrated AI assistants.

## Core Features

### 1. IDE Core
- **Monaco Editor** with syntax highlighting for 20+ languages
- **File Tree** with create, rename, delete operations
- **Live Preview** for HTML/CSS/JS projects
- **Terminal/Console** with code execution output
- **Project Templates** (React, Python, Game Canvas, etc.)

### 2. AI Team Integration (GPT-4o Powered)
- **Dooski_ai** - Code Expert (fast implementation)
- **Drewski_ai** - Assistant (explanations & learning)
- **King Shadow Reaper** - Architect (strategic planning)
- **Emperor Reaperus Prime** - Supreme Orchestrator (coordinates all)

### 3. AI Team Panel (NEW - Jan 24, 2026)
Dedicated right sidebar panel with 3-stacked layout:
- **TOP**: Live Code Preview + Activity Log
- **MIDDLE**: Chat history with AI agents
- **BOTTOM**: User input with file type selection

Features:
- Dropdown + Tab-based agent selection
- "AI Recommends" or "I Choose" file type modes
- Apply code to editor / Create new file actions
- Quick action buttons (Explain, Fix bugs, Optimize)
- Collapsible panel

### 4. Personal API Connection (NEW - Jan 24, 2026)
Connect your own AI service (Leviathan OS) right after login:
- Modal appears on first login (can skip)
- "Connect API" button always available in Dashboard header
- Supports custom API Base URL and Token
- Benefits listed: custom models, private analysis, advanced orchestration
- Can configure later from Editor's "Leviathan AI" panel

### 5. Authentication
- JWT-based username/password auth
- Password reset functionality
- 7-day token expiration

### 5. GitHub Sync
- Backend API for pushing files to GitHub
- Token verification and repository management

### 6. Keep-Alive Mechanism
- Backend self-ping every 14 minutes
- Prevents service spin-down on Render

## Tech Stack
- **Frontend**: React, Monaco Editor, TailwindCSS, Shadcn/UI
- **Backend**: FastAPI, Motor (async MongoDB)
- **Database**: MongoDB
- **AI**: emergentintegrations (GPT-4o via EMERGENT_LLM_KEY)

## User Credentials
- **Username**: kingshadowreaper
- **Password**: NewStrongPassword123!

## File Structure
```
/app
├── backend/
│   ├── server.py            # Main FastAPI app (1140 lines)
│   ├── ai_service.py        # LLM integration with Phase 3 & 4
│   ├── ai_team_advanced.py  # Model pools, routing, analytics
│   ├── auth.py              # JWT authentication
│   ├── github_service.py    # GitHub API integration
│   ├── code_execution.py    # Multi-language code runner
│   ├── keep_alive.py        # Background keep-alive
│   ├── models.py            # Pydantic models
│   └── routes/              # Route modules (for future refactoring)
│       ├── ai_routes.py
│       └── github_routes.py
├── frontend/src/
│   ├── components/
│   │   ├── Editor.jsx           # Main editor (580 lines)
│   │   ├── AITeamPanel.jsx      # AI workspace with Phase 3 & 4
│   │   ├── APIConnectionModal.jsx # Personal API setup
│   │   ├── Dashboard.jsx        # Project management
│   │   ├── GitHubSync.jsx       # GitHub integration UI
│   │   ├── LeviathanPanel.jsx   # Leviathan AI panel
│   │   └── FileTree.jsx         # File operations
│   └── services/
│       ├── api.js
│       └── aiService.js         # AI service with all Phase 3 & 4 APIs
└── memory/
    └── PRD.md
```

## Completed Features (Jan 31, 2026)
- [x] Full IDE with Monaco editor
- [x] JWT authentication
- [x] Project templates
- [x] AI Team integration (GPT-4o)
- [x] GitHub sync backend
- [x] Keep-alive mechanism
- [x] Collapsible sidebar and console
- [x] **AI Team Panel** - Dedicated chat workspace with code preview
- [x] **Personal API Connection** - Connect Leviathan OS after login
- [x] **Phase 3: Model Pool Management** - Smart routing, fallbacks, multi-model support
- [x] **Phase 4: Intelligence Layer** - Context memory, user preferences, analytics

## Backlog / Future Tasks
- [ ] End-to-end GitHub sync testing with real token
- [ ] AI Team Phase 5+ (advanced multi-agent chaining)
- [ ] Code refactoring (split large components)
- [ ] Performance optimizations
- [ ] Real-time collaboration features

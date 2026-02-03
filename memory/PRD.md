# KSR Shiesty Vibes IDE - Product Requirements Document

## Overview
A feature-rich, web-based IDE named "KSR Shiesty Vibes IDE" - a Replit-style coding environment with integrated AI assistants powered by GPT-4o.

## Core Features

### 1. IDE Core
- **Monaco Editor** with syntax highlighting for 20+ languages
- **File Tree** with create, rename, delete operations
- **Live Preview** for HTML/CSS/JS projects
- **Terminal/Console** with code execution output
- **Project Templates** (React, Python, Game Canvas, HTML5, Node.js)
- **Collapsible sidebar and console** for flexible workspace

### 2. AI Team Integration (GPT-4o Powered)
- **Dooski_ai** 🤖 - Code Expert (fast implementation)
- **Drewski_ai** 🎓 - Assistant (explanations & learning)
- **King Shadow Reaper** 👑 - Architect (strategic planning)
- **Emperor Reaperus Prime** 💀 - Supreme Orchestrator (coordinates all)

### 3. AI Panel - 3 Tabs
**Agent Tab (Default)** - Autonomous Agent
- Intent classification from natural language
- Asks clarifying questions before acting
- Creates execution plans with multiple steps
- Auto-generates code and creates files
- Supports: "Build me a game", "Create a todo app", etc.

**Team Tab** - AI Team Chat
- Chat with individual AI agents
- Smart routing "Auto" mode
- Code review and orchestration panels

**Chat Tab** - Persistent Chat
- File uploads with security scanning
- Conversation history saved to MongoDB

### 4. Phase 6: Autonomous Agent (NEW)
- **Intent Classification** - Detects: create_project, add_feature, fix_bug, refactor, explain, creative
- **Clarifying Questions** - Asks up to 3 questions to understand user intent
- **Project Templates** - web_app, react_app, python_script, api_server, game, cli_tool
- **Execution Plans** - Multi-step plans with create_project, generate_code, create_file
- **GPT Code Generation** - Uses Dooski to generate real code
- **Session Management** - Tracks state across conversation

### 5. Security System
**Brute Force Protection**
- Account lockout after 5 failed attempts (15 min)
- IP block after 20 failed attempts (1 hour)
- Rate limiting: 10 auth requests/min per IP

**Auto-Ban System** (NEW)
- SQL Injection/XSS detection → 7 day ban
- Brute force attack → 3 day ban
- Rate limit abuse → 24 hour ban
- Security scanner detection → 30 day ban
- Repeat offenders → PERMANENT ban
- Persistent bans stored in MongoDB

**Security Dashboard**
- Real-time Security HUD in editor header
- Full dashboard at /security route
- View/manage banned IPs
- Threat activity logs

### 6. GitHub Integration (NEW)
**Full Account Integration:**
- Connect GitHub account with Personal Access Token
- View user profile (avatar, name, public repos)
- List all repositories (owner + collaborator)
- Import repos as IDE projects (up to 50 files)
- Auto-detect project language

**Endpoints:**
- `POST /api/github/connect` - Connect account, store token
- `GET /api/github/repos?token=...` - List user's repos
- `POST /api/github/import` - Import repo as project
- `POST /api/github/push` - Sync project to GitHub

### 7. Personal API Connection
Connect your own AI service (Leviathan OS) right after login:
- Modal appears on first login (can skip)
- "Connect API" button always available in Dashboard header
- Supports custom API Base URL and Token

### 5. Phase 3: Model Pool Management
- **Smart Routing** - AI analyzes requests and picks best agent
- **Model Pools** - Each agent has primary + fallback models
- **Task Classification** - bug_fixing, code_generation, architecture, etc.
- **Complexity Scoring** - Routes complex tasks to Emperor automatically
- **Fallback Strategies** - Automatic retry with secondary models

### 6. Phase 4: Intelligence Layer
- **Context Memory** - Maintains conversation history per session
- **User Preferences** - Verbosity, expertise level, preferred agent
- **Analytics Tracking** - Requests, success rates, common tasks
- **Personalized Recommendations** - Suggests agents based on usage

### 7. Phase 5: Multi-Agent Orchestration ⚡ NEW
- **Orchestration Patterns**:
  - **Full Feature** - Build complete features (King → Dooski → Drewfilmedit → Drew Shiesty)
  - **Code Review** - Comprehensive review (Drew Shiesty → King → Drewski)
  - **Bug Hunt** - Find and fix bugs (Dooski → Drew Shiesty)
  - **Refactor** - Clean and optimize (King → Dooski → Drew Shiesty)
  - **UI Overhaul** - Complete redesign (King → Drewfilmedit → Dooski)
- **Specialists**:
  - **Drewfilmedit** 🎬 - Visual & Media Expert (UI/UX, CSS, animations)
  - **Drew Shiesty** 🛡️ - Security & Performance (audits, optimization)
- **Automated Code Review** - Real-time analysis with all specialists
- **Chain Execution** - Step-by-step multi-agent task completion

### 8. Authentication
- JWT-based username/password auth
- Password reset functionality
- 7-day token expiration

### 9. GitHub Sync
- Backend API for pushing files to GitHub
- Token verification and repository management
- Ready for e2e testing with real Personal Access Token

### 10. Keep-Alive Mechanism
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
│   ├── server.py            # Main FastAPI app (REFACTORED - modular)
│   ├── ai_service.py        # LLM integration with Phase 3 & 4
│   ├── ai_team_advanced.py  # Model pools, routing, analytics
│   ├── ai_orchestration.py  # Phase 5 orchestration engine
│   ├── auth.py              # JWT authentication
│   ├── advanced_auth.py     # Email verification, PIN, invites
│   ├── github_service.py    # GitHub API integration
│   ├── code_execution.py    # Multi-language code runner
│   ├── keep_alive.py        # Background keep-alive
│   ├── models.py            # Pydantic models
│   ├── chat_service.py      # Persistent chat sessions
│   ├── security_service.py  # Security monitoring
│   ├── security_middleware.py # Rate limiting, threat detection
│   ├── collaboration.py     # N64-style collaboration
│   ├── omniui.py            # UI customization
│   └── routes/              # Route modules (REFACTORED)
│       ├── ai_routes.py     # AI, orchestration, code review
│       ├── auth_routes.py   # Auth, PIN, invites
│       ├── chat_routes.py   # Persistent chat sessions
│       ├── project_routes.py # Projects, files, templates
│       ├── security_routes.py # Security dashboard
│       ├── github_routes.py # GitHub sync
│       ├── collab_routes.py # Collaboration
│       └── omniui_routes.py # UI themes
├── frontend/src/
│   ├── components/
│   │   ├── Editor.jsx           # Main editor (600+ lines)
│   │   ├── AITeamPanel.jsx      # AI workspace with Phase 3-5
│   │   ├── OrchestrationPanel.jsx # Phase 5 orchestration UI
│   │   ├── CodeReviewPanel.jsx  # Automated code review
│   │   ├── APIConnectionModal.jsx # Personal API setup
│   │   ├── Dashboard.jsx        # Project management
│   │   ├── GitHubSync.jsx       # GitHub integration UI
│   │   ├── LeviathanPanel.jsx   # Leviathan AI panel
│   │   ├── CommandHandler.jsx   # AI command center (Ctrl+K)
│   │   └── FileTree.jsx         # File operations
│   ├── services/
│   │   ├── api.js              # Core API service
│   │   └── aiService.js        # AI service with all Phase 3-5 APIs
│   └── index.css               # Custom animations & styles
└── memory/
    └── PRD.md
```

## API Endpoints

### Core
- `GET /api/` - API root
- `GET /api/health` - Health check
- `GET /api/ping` - Keep-alive

### Authentication
- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login
- `POST /api/auth/reset-password` - Reset password

### Projects
- `GET /api/projects` - List projects
- `POST /api/projects` - Create project
- `POST /api/projects/from-template` - Create from template
- `GET /api/templates` - List templates

### AI Team (Phase 1-4)
- `GET /api/ai/personalities` - Get agents
- `POST /api/ai/chat` - Chat with agent (supports 'auto' routing)
- `POST /api/ai/smart-route` - Get routing suggestion
- `GET /api/ai/team-config` - Model pool config
- `GET /api/ai/preferences` - User preferences
- `POST /api/ai/preferences` - Update preferences
- `GET /api/ai/user-analytics` - Usage analytics
- `GET /api/ai/agent-stats` - Agent performance

### Phase 5: Orchestration
- `GET /api/ai/orchestrate/patterns` - Available patterns
- `POST /api/ai/orchestrate/detect` - Detect needed pattern
- `POST /api/ai/orchestrate/start` - Start chain
- `GET /api/ai/orchestrate/{id}/next` - Get next step
- `POST /api/ai/orchestrate/{id}/complete` - Complete step
- `GET /api/ai/orchestrate/{id}/summary` - Chain summary
- `POST /api/ai/code-review` - Automated code review

### GitHub
- `POST /api/github/verify` - Verify token
- `POST /api/github/push` - Push to repo
- `POST /api/github/pull` - Pull from repo

## Completed Features (Jan 31, 2026)
- [x] Full IDE with Monaco editor
- [x] JWT authentication with password reset
- [x] Project templates (5 types)
- [x] AI Team integration (GPT-4o) - 4 main agents
- [x] AI Team Panel with 3-stacked layout
- [x] Personal API Connection modal
- [x] GitHub sync backend
- [x] Keep-alive mechanism
- [x] Collapsible sidebar and console
- [x] **Phase 3: Model Pool Management** ✅
- [x] **Phase 4: Intelligence Layer** ✅
- [x] **Phase 5: Multi-Agent Orchestration** ✅
- [x] **Automated Code Review** ✅
- [x] **Custom CSS animations** ✅

## Deployment Fixes (Feb 2, 2026)
- [x] Fixed bcrypt version incompatibility (pinned to 3.2.2 for passlib)
- [x] Added root-level `/health` endpoint for Kubernetes probes
- [x] Cleaned corrupted `.gitignore` file blocking .env files

## Security & Persistent Chat (Feb 3, 2026)
- [x] **Security Middleware** - Rate limiting, threat detection, IP blocking
- [x] **File Security Scanner** - Malware detection, code vulnerability analysis
- [x] **Persistent Chat Panel** - Database-backed conversation history
- [x] **File Upload with Scanning** - Auto-scan uploads for threats
- [x] **AI Guardian** - System health monitoring, anomaly detection
- [x] **Audit Logging** - Security event tracking
- [x] **Security API Endpoints** - Dashboard, metrics, alerts, blocked IPs

### Security Features Implemented:
- Detects: eval(), exec(), os.system(), pickle.loads(), SQL injection, XSS, prompt injection
- Risk scoring: safe → low → medium → high → critical
- Recommendations provided for each vulnerability
- Real-time request monitoring and rate limiting

## Advanced Authentication System (Feb 3, 2026)
- [x] **Email Verification** - Resend integration (noreply@shadowcitadel.black)
- [x] **Password Reset Flow** - Secure email-based reset with tokens
- [x] **Whitelist-Only Registration** - Invite codes required (KSR-XXXX-XXXX format)
- [x] **Email Invitations** - Send invite links to specific emails
- [x] **PIN Authentication** - 4-8 digit backup auth (5 attempts, 30min lockout)
- [x] **WebAuthn/Passkey Support** - Device biometrics (Face ID, Touch ID, fingerprint)
- [x] **Security Alerts** - Email notifications for password changes, suspicious activity
- [x] **Invite Management** - Generate, list, deactivate invite codes

### Auth API Endpoints:
- `POST /api/auth/verify-email` - Verify email with token
- `POST /api/auth/forgot-password` - Request password reset
- `POST /api/auth/reset-password` - Reset password with token
- `POST /api/auth/pin/setup` - Set up PIN
- `POST /api/auth/pin/verify` - Verify PIN
- `POST /api/auth/passkey/register` - Register WebAuthn credential
- `GET /api/auth/passkey/credentials` - List passkeys
- `POST /api/auth/invite/generate` - Generate invite code
- `POST /api/auth/invite/send-email` - Send email invitation (now includes invite code in email)
- `GET /api/auth/whitelist/status` - Get whitelist stats

## Security Dashboard UI (Feb 3, 2026) ✅
- [x] **Security HUD** - Mini health indicator in Editor header
  - Live pulse animation
  - Health score (0-100)
  - Request count
  - Threat & alert badges
  - Click to navigate to full dashboard
- [x] **Full Security Dashboard** (`/security` route)
  - AI Guardian health gauge (animated ring)
  - Real-time metrics cards (requests, blocked, threats, auth failures)
  - Tab navigation: Overview, Threats, Blocked, Audit
  - Blocked IPs management (block/unblock)
  - Audit log viewer with filtering
  - Grid background with scan line animation
  - LIVE indicator
- [x] **Email invites now include invite code** for copy/paste convenience

## Editor.jsx Refactor Complete (Feb 3, 2026)
- [x] **Refactored Editor.jsx** - Monolithic 665 lines → modular components
- Main Editor.jsx: 259 lines (orchestrates sub-components)
- Sub-components created in `/components/editor/`:
  - `EditorHeader.jsx` (175 lines) - Banner, navigation, buttons
  - `FileSidebar.jsx` (70 lines) - Collapsible file tree
  - `CodeEditorPane.jsx` (78 lines) - Monaco editor + right panels
  - `ConsolePanel.jsx` (60 lines) - Collapsible console output
  - `AIPanelSidebar.jsx` (176 lines) - AI Team/Persistent Chat tabs
- Utility functions extracted to `/utils/languageUtils.js`
- All regression tests passed (6/6)

## Backend Refactor Complete (Feb 3, 2026)
- [x] **Refactored server.py** - Monolithic 2000+ lines → modular route files
- Modular routes: auth, projects, AI, chat, security, github, collab, omniui
- Clean separation of concerns
- All tests passing (18 tests, 100% success rate)

## App Hub/Launcher (Feb 3, 2026) ✅
- [x] **App Hub Backend** - Complete marketplace API with app listings, categories, purchases
- [x] **Stripe Integration** - Checkout sessions for paid tiers, webhook support
- [x] **PayPal Integration** - Order creation and capture via REST API (live)
- [x] **Coinbase Commerce** - Charge creation (requires valid API key from user)
- [x] **Free Tier Support** - Auto-purchase for $0 tiers
- [x] **App Hub Frontend** - Full UI with categories, search, filtering, app details, payment dialogs
- [x] **Purchase Tracking** - "Owned" badges, My Purchases section

### App Hub API Endpoints:
- `GET /api/hub/apps` - List apps with filtering (category, featured, search)
- `GET /api/hub/apps/{id}` - Get app details
- `GET /api/hub/categories` - List categories
- `GET /api/hub/my-purchases` - User's purchased apps
- `POST /api/hub/payments/stripe/checkout` - Create Stripe checkout
- `POST /api/hub/payments/paypal/create-order` - Create PayPal order
- `POST /api/hub/payments/coinbase/create-charge` - Create crypto charge

## Advanced Autonomous Agent (Feb 3, 2026) ✅
- [x] **Multi-Phase Workflow** - Discovery → Clarification → Architecture → Planning → Confirmation → Execution
- [x] **Thorough Clarifying Questions** - 8+ questions covering functionality, tech stack, data model, UI preferences
- [x] **Systems Design Thinking** - AI generates professional architecture with file structure
- [x] **20-Year Experience Mode** - Professional coding standards and best practices
- [x] **Real Code Generation** - Generates production-ready code using GPT-4o
- [x] **Dual Agent UI** - "Pro" (advanced) and "Quick" (simple) agent tabs

### Advanced Agent API Endpoints:
- `POST /api/ai/agent/v2/chat` - Main agent chat endpoint
- `POST /api/ai/agent/v2/execute` - Continue execution plan
- `GET /api/ai/agent/v2/session/{id}` - Get session status
- `POST /api/ai/agent/v2/reset` - Reset session
- `GET /api/ai/agent/v2/llm-providers` - Get LLM provider info

## OmniUI & Collaboration (Feb 3, 2026) ✅
- [x] **OmniUI Component** - AI-powered UI customization
  - Preset themes (Midnight, Ocean, Forest, Sunset, Cyberpunk, Minimal)
  - AI Theme Designer - Describe your ideal theme and AI generates colors
  - Layout presets (Default, Code First, Balanced, Minimal, Wide)
  - Editor preferences (font size, tab size, line numbers, minimap, animations)
  - Live preview mode
- [x] **N64 Split Screen Collaboration**
  - Create/join sessions with 6-character codes
  - Layout options (Single, 2P Vertical, 2P Horizontal, 4P Quad)
  - Player indicators with cursor positions
  - Quick chat functionality
- [x] **Project Memory Service**
  - Stores project history for agent context
  - Tracks tech stack, file structure, and user patterns
  - Suggests connections between related projects
  - Enables systems-level thinking across app ecosystem
- [x] **Project Timeline View**
  - Visual timeline of all projects grouped by month
  - Grid and Connections view modes
  - Filter by recent/connected projects
  - Click to open project details and navigate to editor
- [x] **Smooth UI Animations**
  - Fluid fadeInUp animations on project cards
  - Card hover lift effects
  - Dialog fade-in animations
  - Progress bar shimmer effects
  - Button hover transforms

### OmniUI/Collab/Timeline API Endpoints:
- `POST /api/memory/record` - Record new project in memory
- `GET /api/memory/history` - Get user's project history
- `POST /api/memory/context` - Get rich context for agent
- `GET /api/memory/related` - Find related projects
- `POST /api/memory/connect` - Link projects together
- `GET /api/omniui/themes` - Get available themes
- `GET/POST /api/omniui/config` - User theme config
- `POST /api/collab/session/create` - Create collab session
- `GET /api/collab/layouts` - Get layout options

## Session Validation Fix (Feb 3, 2026) ✅
- [x] Token validation on app startup
- [x] Cache prevention headers
- [x] Clear session button with hard refresh
- [x] Potential bug noted for monitoring

## Backlog / Future
- [ ] **End-to-end GitHub sync testing (P2)** - Test with real PAT
- [ ] **Autonomous Agent Code Execution (P1)** - Actually create files and write code from agent plans
- [ ] Live Collaboration (N64 split-screen, invite links, sync controls)
- [ ] OmniUI (AI-powered UI customization wizard)
- [ ] Voice commands integration
- [ ] Custom iris scanning via camera + ML
- [ ] Plugin/extension system
- [ ] AI Team Phase 6+ (advanced learning)


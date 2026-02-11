# KSR Shiesty Vibes IDE - Product Requirements Document

## Overview
A feature-rich, web-based IDE with AI assistants, real-time collaboration, and **marketplace with commission model**.

## App Flow
```
Login → App Hub → Build with AI / My Projects → Editor → Submit App → Admin Review → Listed
```

---

## ✅ COMPLETED FEATURES

### Marketplace & Business Model (NEW - Feb 2026)
**Pricing Structure:**
- **Basic ($5.42/mo)**: Use KSR Shiesty Vibes IDE (includes 8.5% FL tax)
- **Seller ($7.59/mo)**: IDE access + list apps on marketplace
- **Commission**: 10% on all app sales to platform owner
- **App Pricing**: $1-$30/month range

**User Rights:**
- Full ownership of their apps
- Can download locally anytime
- Can use own GitHub repos
- Can pull project at any time (even during review)
- $5 basic + $2 listing fees are non-refundable

**App Submission Workflow:**
1. User completes app in IDE
2. Automated security scan (antivirus, malware, malicious code patterns)
3. Email notification to admin via Resend
4. Admin reviews with full access
5. Admin approves/rejects (reasons: inappropriate, exploitation, poor quality)
6. Upon approval, app listed at approved price

**Admin Features:**
- `kingshadowreaper` has admin access to ALL apps
- View pending submissions queue
- Approve/reject with notes
- Commission tracking dashboard
- Right to decline any app

### API Endpoints (Marketplace)
- `GET /api/hub/subscription` - Get pricing & subscription status
- `POST /api/hub/subscription/upgrade` - Upgrade tier
- `POST /api/hub/submit-app` - Submit app for review
- `POST /api/hub/scan-project` - Run security scan
- `GET /api/hub/submissions/pending` - Admin: pending apps
- `POST /api/hub/submissions/{id}/approve` - Admin: approve
- `POST /api/hub/submissions/{id}/reject` - Admin: reject
- `GET /api/hub/admin/commissions` - Admin: commission summary
- `GET /api/hub/seller/earnings` - Seller: earnings

### Security Scanner
Detects:
- `eval()`, `exec()`, `subprocess` calls
- Shell command injection
- Cookie/storage theft
- Iframe injection
- Known malware signatures (keylogger, cryptominer, etc.)

---

### Core IDE
- Monaco Editor (20+ languages)
- File Tree, Live Preview, Terminal
- Project Templates

### Pro Agent (FIXED)
- Multi-phase workflow: Discovery → Clarification → Architecture → Planning → Execution
- **Creates actual projects and files** with generated code
- Voice input support

### Live Collaboration
- WebSocket-based real-time sync
- 4-player N64-style split screen

### Payments
- Stripe (configured)
- PayPal (configured)
- Coinbase Commerce (user API key issue)

---

## Test Credentials
- **Admin**: kingshadowreaper / KSR2024!
- **GitHub**: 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

## Key Files
- `/app/backend/app_submission_service.py` - Submission & commission logic
- `/app/backend/routes/app_hub_routes.py` - Marketplace API routes
- `/app/backend/auth.py` - JWT with admin flag

## Next Steps
- Frontend UI for subscription upgrade flow
- Frontend UI for admin approval queue
- Seller earnings dashboard

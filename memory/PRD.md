# KSR Shiesty Vibes IDE - Product Requirements Document

## Overview
A feature-rich, web-based IDE with AI assistants, marketplace, and inclusive authentication. **"Make Coding a Sport"** 🏆

## App Flow
```
Login/OAuth → App Hub → Build with AI / My Projects → Editor → Submit App → Admin Review → Listed
```

---

## ✅ COMPLETED FEATURES

### Enhanced Authentication (NEW - Feb 2026)

**Email Features (via Resend):**
- ✅ Email verification on signup
- ✅ Forgot password with reset link
- ✅ Grace period warning emails

**PIN Quick Login:**
- ✅ 6-digit PIN for fast access
- ✅ Monthly expiry (30 days)
- ✅ Auto-reset on password change

**OAuth Providers (Inclusive - No OS Wars!):**
- Google (universal)
- Apple (iOS/Mac)
- GitHub (devs)
- GitLab (open source)
- Bitbucket (Atlassian)
- Discord (community)
- Replit (fellow builders)
- Microsoft (enterprise - optional)

**Subscription Grace Period:**
- 32 days inactive → 2 day notice
- 3rd day → 24hr final warning
- If no action → Apps delisted (NOT deleted)
- User keeps: local download, email export, GitHub push
- Renew: $5 to build, $7 to list again

### API Endpoints (Auth)
- `POST /api/auth/verify-email/send` - Send verification
- `POST /api/auth/verify-email/confirm` - Confirm token
- `POST /api/auth/forgot-password` - Request reset
- `POST /api/auth/reset-password` - Reset with token
- `POST /api/auth/pin/set` - Set 6-digit PIN
- `POST /api/auth/pin/verify` - Login with PIN
- `GET /api/auth/pin/status` - PIN expiry info
- `GET /api/auth/oauth/providers` - List providers
- `GET /api/auth/oauth/connections` - User's linked accounts

---

### Marketplace & Business Model
**Pricing (with 8.5% FL tax):**
- Basic: $5.42/mo (IDE access)
- Seller: $7.59/mo (IDE + list apps, 10% commission)
- App prices: $1-$30/month

**Admin:** Only `kingshadowreaper` is platform admin
**Users:** Get admin privileges for THEIR OWN apps only (seller tier)

---

### Core IDE
- Monaco Editor (20+ languages)
- File Tree, Live Preview, Terminal
- Pro Agent (creates actual projects/files)
- Live Collaboration (4-player N64 split screen)

---

## Test Credentials
- **Admin**: kingshadowreaper / KSR2024!
- **PIN**: 123456 (set for admin account)

## Key Files
- `/app/backend/enhanced_auth_service.py` - Email, PIN, OAuth, grace period
- `/app/backend/app_submission_service.py` - Marketplace logic
- `/app/backend/routes/auth_routes.py` - Auth endpoints

## Pending Setup (User Action Required)
1. **Resend Domain**: Verify `shadowcitadel.black` at https://resend.com/domains
2. **OAuth Keys**: Add to `.env`:
   - `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`
   - `APPLE_CLIENT_ID`, `APPLE_CLIENT_SECRET`
   - `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`
   - `GITLAB_CLIENT_ID`, `GITLAB_CLIENT_SECRET`
   - `DISCORD_CLIENT_ID`, `DISCORD_CLIENT_SECRET`

## Next Steps
1. Verify Resend domain for email functionality
2. Set up OAuth app credentials for chosen providers
3. Build frontend UI for PIN/OAuth login
4. Implement WebAuthn/Passkey after domain deployment

# Q-Veritas — Authentication & Security Audit (Milestone 2A)

**Document Identifier:** QV-AUTH-SEC-001  
**Date:** November 12, 2026

---

## 1. Audited Controls & Remediations

| Security Control | Finding | Remediation Applied | File Reference |
|---|---|---|---|
| **Password Hashing** | `bcrypt` with per-user random salt (`hash_password`, `verify_password`). | Verified; plaintext passwords never logged or returned. | `backend/core/auth.py` |
| **JWT Signing & Expiration** | HS256 JWT with `exp` (`JWT_EXPIRE_MINUTES=1440`) and `tv` (token version). | Added `token_version` claim for server-side revocation. | `backend/core/auth.py` |
| **Session Revocation (Logout)** | Logout only cleared browser cookie; stolen JWT remained valid until `exp`. | Added `POST /api/v1/auth/logout` incrementing `user.token_version` + BFF revocation call in `DELETE /api/auth/me`. | `backend/api/routes/auth.py`, `frontend/app/api/auth/me/route.ts` |
| **Auth Rate Limiting** | `/auth/register` and `/auth/login` lacked SlowAPI limits. | Added `5/minute` on `/register` and `10/minute` on `/login`. | `backend/api/routes/auth.py` |
| **Cookie Attributes** | `HttpOnly` and `SameSite=Lax` present; `Secure` missing in prod. | Added `secure: process.env.NODE_ENV === "production"` in `AUTH_COOKIE_OPTIONS`. | `frontend/lib/bff.ts` |
| **CSRF Protection** | Cookie-authenticated BFF mutations lacked Origin/Referer check. | Added `verifySameOrigin()` on `login`, `register`, `logout`, and `history DELETE`. | `frontend/lib/bff.ts` |
| **Production Secret & DB Guard** | Production allowed empty `MONGODB_URI` and default `JWT_SECRET_KEY`. | Enforced non-default `API_KEY`, `JWT_SECRET_KEY`, and non-empty `MONGODB_URI` in `validate_production_security()` + fail-closed `init_db()`. | `backend/core/config.py`, `backend/core/database.py` |
| **Ownership & Isolation** | `history` routes checked `user_id` unless `admin`. | Verified cross-user `GET` / `DELETE` isolation (`403 Forbidden`) in tests. | `backend/api/routes/history.py` |
| **Secret Isolation** | BFF injects `X-API-Key` and `X-User-Token` server-side only. | Verified by `tests/security/test_bundle_secrets.py`. | `frontend/lib/bff.ts` |

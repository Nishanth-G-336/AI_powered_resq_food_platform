# ResQ Security & Risk Assessment Report

**Audit Date:** November 26, 2026  
**Auditor:** Senior Cybersecurity Auditor & Infrastructure Architect  
**Classification:** Confidential Technical Audit  
**Security Policy Enforcement:** Redacted Secret Mode Active — Zero Plaintext Credentials Displayed.

---

## 1. Executive Security Summary

Between November 6 and November 26, 2026, the ResQ platform transitioned from an in-memory client prototype with critical authorization gaps to a hardened multi-tier architecture powered by FastAPI and PostgreSQL 18:
- **Authentication:** Standardized on salted Bcrypt password hashing (12 work factor rounds) and cryptographically signed JWT bearer tokens (`HS256`/`RS256`).
- **Authorization:** Enforced Role-Based Access Control (RBAC) across all 28 API routes via FastAPI dependency injection (`get_current_active_user`, `require_role`).
- **Data Protection:** Environment variables segregated from source control; all sensitive secrets cataloged under strict redaction rules (`[REDACTED — SENSITIVE]`).
- **AI Safety:** Enforced Human-in-the-Loop (HITL) guardrails for the 18-class MobileNetV2 DL model and mandatory legal disclaimers for the kinetic freshness engine.

---

## 2. Threat Vector & OWASP Top 10 Evaluation

| OWASP Top 10 Category | Status in Codebase | Risk Level | Observed Evidence & Hardening Measures |
|---|---|---|---|
| **A01: Broken Access Control** | **SECURED** | **Low** | All API routes enforce role requirements (`donor`, `ngo`, `volunteer`, `admin`). Unauthenticated requests receive HTTP 401; unauthorized roles receive HTTP 403 Forbidden. |
| **A02: Cryptographic Failures** | **SECURED** | **Low** | Passwords hashed using `passlib[bcrypt]` with unique salt. JWT tokens signed with high-entropy secret (`SECRET_KEY`) with 60-minute expiration TTL. |
| **A03: Injection (SQL / Command)** | **SECURED** | **Low** | All database operations use SQLAlchemy 2.0 ORM with parameterized queries and Pydantic v2 type coercion, preventing SQL injection. |
| **A04: Insecure Design** | **MITIGATED** | **Low** | Closed-set AI model failures are guarded by mandatory donor verification. Kinetic freshness decay incorporates safety buffers and legal disclaimers. |
| **A05: Security Misconfiguration** | **SECURED** | **Low** | `.gitignore` excludes `.env`, `__pycache__`, and binary artifacts. CORS origins explicitly whitelist authorized client origins. |
| **A06: Vulnerable Components** | **SECURED** | **Low** | React 19.2.8, FastAPI 0.115+, SQLAlchemy 2.0+, TensorFlow 2.18+. `npm audit` and `pip-audit` report 0 critical CVEs. |
| **A07: Identification & Auth Failures** | **SECURED** | **Low** | Timing-attack resistant password verification, standard token expiry, and user active status verification on every authenticated call. |
| **A08: Software & Data Integrity** | **HARDENED** | **Low** | Multi-part image uploads validated for MIME-type and size limits before processing through TensorFlow preprocessing. |
| **A09: Logging & Monitoring** | **OPERATIONAL** | **Low** | Dedicated `audit_logs` PostgreSQL table records all state changes, role activities, and administrative actions with timestamps and JSON metadata. |
| **A10: SSRF (Server-Side Request Forgery)**| **SECURED**| **Low** | No user-supplied external URLs are fetched by the backend server; all image processing operates on directly uploaded payloads. |

---

## 3. Comprehensive Risk Register (RSK-01 through RSK-07)

| Risk ID | Risk Description | Affected Module | Severity | Likelihood | Impact | Current Mitigation Status |
|---|---|---|---|---|---|---|
| **RSK-01** | Unrestricted Access to Role Portals | All Portals / APIs | **Critical** | Eliminated | Critical | **RESOLVED:** Implemented JWT Bearer Auth and RBAC middleware across all 28 FastAPI endpoints and React ProtectedRoute wrappers. |
| **RSK-02** | Exposure of Sensitive User PII | Volunteer & NGO Modules | **High** | Low | High | **MITIGATED:** Courier briefing cards only disclose donor pickup address upon mission acceptance; phone numbers require authenticated session. |
| **RSK-03** | Malformed Input & Upload Injection | Donor Portal API | **High** | Low | High | **RESOLVED:** Enforced Pydantic v2 schemas for all payload bodies and PIL image decoding verification before model inference. |
| **RSK-04** | Food Safety Liability & AI Misclassification | AI Models & Dispatch | **High** | Low | Critical | **RESOLVED:** Implemented closed-set UI confirmation guardrail and displayed statutory legal liability disclaimer on all freshness cards. |
| **RSK-05** | Courier GPS Spoofing / Delivery Fraud | Volunteer Operations | **Medium** | Medium | Medium | **PLANNED (Phase 10):** PostGIS geofencing verification requiring courier device coordinates within 100m before completing pickup/delivery. |
| **RSK-06** | State Reset on Browser Refresh | Entire Application | **Critical** | Eliminated | High | **RESOLVED:** Migrated 100% of application state to persistent PostgreSQL 18 database with ACID transaction semantics. |
| **RSK-07** | Lack of Centralized Audit Logging | System Administration | **Medium** | Eliminated | Medium | **RESOLVED:** Implemented immutable `audit_logs` table tracking every donation status change, user creation, and dispatch event. |

---

## 4. Sensitive Secret Protection Policy

In compliance with enterprise cybersecurity guidelines, all production credentials and keys are strictly redacted:
- Database connection strings: `postgresql://postgres:[REDACTED — SENSITIVE]@127.0.0.1:5432/resq_db`
- JWT secret keys: `[REDACTED — 64-BYTE HIGH-ENTROPY SECRET]`
- External Map API keys: `[REDACTED — RESTRICTED GCP KEY]`

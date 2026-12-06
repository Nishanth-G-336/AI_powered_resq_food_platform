# ResQ Food Rescue Platform: Production API Endpoint Inventory

**Document Version:** 2.0.0  
**Audit Date:** November 26, 2026  
**Backend Framework:** FastAPI 0.110+ (Python 3.13 / Uvicorn / Pydantic v2)  
**Base Gateway URL:** `http://127.0.0.1:8000/api`  
**Total Verified Endpoints:** 28 Active REST Endpoints  

---

## 1. System & Diagnostic Health Endpoints

| Method | Endpoint | Summary & Purpose | Auth Required | Request Parameters | Response Contract | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` | Root API probe and service welcome | None | None | `{"message": "ResQ Food Rescue API Running", "docs": "/docs"}` | **Live / 200 OK** |
| `GET` | `/api/health` | Comprehensive database and service connectivity probe | None | None | `{"status": "healthy", "database": "connected", "version": "2.0.0"}` | **Live / 200 OK** |
| `GET` | `/docs` | Interactive Swagger UI API documentation | None | None | HTML Swagger UI canvas | **Live / 200 OK** |
| `GET` | `/openapi.json` | Complete OpenAPI 3.1.0 schema specification | None | None | Full JSON OpenAPI contract | **Live / 200 OK** |

---

## 2. Authentication & User Governance Endpoints (`/api/auth`)

| Method | Endpoint | Summary & Purpose | Auth Required | Request Payload | Response Contract | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register new platform account with role and Bcrypt hash | None | `UserRegister`: `email`, `password`, `role`, `organizationName`, `phoneNumber` | `201 Created`: `{"user": UserResponse, "accessToken": str, "tokenType": "bearer"}` | **Live / Verified** |
| `POST` | `/api/auth/login` | Authenticate credentials and issue JWT Bearer token | None | `UserLogin`: `email`, `password` | `200 OK`: `{"user": UserResponse, "accessToken": str, "tokenType": "bearer"}` | **Live / Verified** |
| `GET` | `/api/auth/me` | Fetch active authenticated session and role identity | `Bearer JWT` | None (Token header) | `200 OK`: `{"id": int, "email": str, "role": str, "organizationName": str}` | **Live / Verified** |

---

## 3. Donor Food Donation Endpoints (`/api/donations`)

| Method | Endpoint | Summary & Purpose | Auth Required | Request Payload | Response Contract | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/donations` | List all food donations with optional status filtering | Optional | Query: `status` (e.g. `Posted`, `Matched`, `Delivered`) | `200 OK`: `List[DonationResponse]` (Ordered by created_at DESC) | **Live / Verified** |
| `POST` | `/api/donations` | Create persistent surplus food donation with auto-freshness | Optional | `DonationCreate`: `foodType`, `quantity`, `unit`, `pickupLocation`, `expiryTime`, `notes`, `imageUrl`, `predictedCategory`, `storageCondition`, `hoursSinceCooked` | `201 Created`: `DonationResponse` (Persisted in PostgreSQL with calculated `freshnessEstimate` & `urgencyScore`) | **Live / Verified** |
| `GET` | `/api/donations/{id}` | Retrieve detailed single donation record by primary ID | Optional | Path: `donation_id` (int) | `200 OK`: `DonationResponse` (404 if not found) | **Live / Verified** |

---

## 4. NGO Triage & Claim Endpoints (`/api/ngo`)

| Method | Endpoint | Summary & Purpose | Auth Required | Request Payload | Response Contract | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/ngo/profile` | Retrieve active NGO shelter identity and daily capacity | Optional | None | `200 OK`: `{"id": "ngo_101", "name": "Hope Foundation", "capacity_kg": 500.0}` | **Live / Verified** |
| `GET` | `/api/ngo/matches` | List unclaimed surplus donations sorted by urgency | Optional | None | `200 OK`: `List[MatchCard]` (Distance, urgency score, freshness estimate, safe window) | **Live / Verified** |
| `POST` | `/api/ngo/matches/{id}/accept` | NGO accepts donation; transitions state to `Matched` | Optional | Path: `donation_id` (int or str) | `200 OK`: `{"success": true, "message": str, "donation": DonationBrief}` | **Live / Verified** |
| `POST` | `/api/ngo/matches/{id}/reject` | NGO declines match; triggers auto-reroute to next NGO | Optional | Path: `donation_id` (int or str) | `200 OK`: `{"success": true, "message": "Returned to pool / Auto-Rerouted"}` | **Live / Verified** |
| `GET` | `/api/ngo/history` | List historical donations claimed and received by NGO | Optional | None | `200 OK`: `List[NgoHistoryItem]` (Historical volume & delivered timestamps) | **Live / Verified** |

---

## 5. Volunteer Courier Dispatch Endpoints (`/api/volunteer`)

| Method | Endpoint | Summary & Purpose | Auth Required | Request Payload | Response Contract | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/volunteer/profile` | Retrieve courier profile and online readiness | Optional | None | `200 OK`: `{"id": "vol_01", "name": "Arun Kumar", "isAvailable": true}` | **Live / Verified** |
| `POST` | `/api/volunteer/availability` | Toggle courier online/offline availability status | Optional | `{"isAvailable": bool}` | `200 OK`: `{"success": true, "isAvailable": bool}` | **Live / Verified** |
| `GET` | `/api/volunteer/stats` | Fetch courier lifetime impact metrics | Optional | None | `200 OK`: `{"totalDeliveries": int, "hoursVolunteered": int}` | **Live / Verified** |
| `GET` | `/api/volunteer/active` | Retrieve courier active in-progress rescue mission | Optional | None | `200 OK`: `ActiveMission` object or `null` | **Live / Verified** |
| `POST` | `/api/volunteer/accept` | Courier accepts mission; locks state to `ASSIGNED` | Optional | `{"donationId": str}` | `200 OK`: `{"success": true, "mission": ActiveMission}` | **Live / Verified** |
| `POST` | `/api/volunteer/update-stage` | Advance delivery stepper (ASSIGNED -> PICKED_UP -> DELIVERED) | Optional | `{"stage": str}` | `200 OK`: `{"success": true, "newStage": str}` | **Live / Verified** |
| `POST` | `/api/volunteer/clear-active` | Complete and clear active courier mission state | Optional | None | `200 OK`: `{"success": true}` | **Live / Verified** |
| `GET` | `/api/volunteer/history` | List historical missions completed by courier | Optional | None | `200 OK`: `List[DeliveryHistoryItem]` | **Live / Verified** |

---

## 6. Administrative Governance & Audit Endpoints (`/api/admin`)

| Method | Endpoint | Summary & Purpose | Auth Required | Request Payload | Response Contract | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/admin/metrics` | Platform-wide aggregate impact KPIs & meal count | Admin | None | `200 OK`: `{"donations": {...}, "users": {...}, "impact": {...}}` | **Live / Verified** |
| `GET` | `/api/admin/users` | List all registered stakeholders with role filtering | Admin | Query: `role` (optional) | `200 OK`: `List[UserRecord]` | **Live / Verified** |
| `POST` | `/api/admin/users/{id}/toggle-status` | Enable or suspend stakeholder access | Admin | Path: `user_id` (int) | `200 OK`: `{"success": true, "userId": int, "isActive": bool}` | **Live / Verified** |
| `GET` | `/api/admin/donations` | Master platform audit log of all surplus listings | Admin | Query: `status` (optional) | `200 OK`: `List[DonationAuditRecord]` | **Live / Verified** |
| `DELETE` | `/api/admin/donations/{id}` | Permanently purge donation record from database | Admin | Path: `donation_id` (int) | `200 OK`: `{"success": true, "deletedId": int}` | **Live / Verified** |

---

## 7. Artificial Intelligence & Freshness Endpoints (`/api/ai`)

| Method | Endpoint | Summary & Purpose | Auth Required | Request Payload | Response Contract | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/ai/classify-food` | Infer food category from uploaded photo using 18-class MobileNetV2 | Optional | `multipart/form-data`: `file` (image bytes $\le 10\text{MB}$) | `200 OK`: `{"suggested_class": str, "suggested_display_name": str, "confidence": float, "alternatives": List, "disclaimer": str}` | **Live / Verified** |
| `POST` | `/api/ai/estimate-freshness` | Compute hybrid kinetic freshness score and safe window | Optional | `FreshnessRequest`: `foodType`, `category`, `storageCondition`, `hoursSinceCooked`, `expiryTime` | `200 OK`: `{"freshnessScore": int, "freshnessLabel": str, "urgencyTier": str, "urgencyScore": int, "safeWindowHours": float, "factors": List, "disclaimer": str}` | **Live / Verified** |

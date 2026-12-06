# ResQ Environment Variables & Configuration Inventory

**Audit Date:** November 26, 2026  
**Auditor:** Senior Software Architect & Cybersecurity Auditor  
**Classification:** Confidential Technical Audit  
**Security Policy Enforcement:** Redacted Secret Mode Active — Zero Plaintext Secrets Displayed.

---

## 1. Executive Configuration Summary

The ResQ platform utilizes a multi-tier configuration architecture segregated between:
1. **Frontend Web Client (`food-rescue-frontend/.env`):** Client-side environment variables prefixed with `VITE_` bundled at build time.
2. **FastAPI Backend Server (`server/.env`):** Server-side environment variables loaded at runtime via Pydantic `BaseSettings` (`server/app/core/config.py`).

In strict adherence to security guidelines, `.gitignore` rules prevent any `.env` file from being committed to Git. All sensitive credentials, database passwords, and JWT signing keys are managed under strict redaction.

---

## 2. Backend Environment Variables (`server/.env`)

| Variable Name | Purpose | Default / Reference Value | Security Classification | Risk & Required Handling |
|---|---|---|---|---|
| `PROJECT_NAME` | Application display identifier | `"ResQ Food Rescue Platform"` | Low (Public) | Standard metadata. |
| `API_V1_STR` | REST API prefix path | `"/api"` | Low (Public) | Standard routing prefix. |
| `DATABASE_URL` | PostgreSQL 18 connection URL | `postgresql://postgres:[REDACTED — SENSITIVE]@127.0.0.1:5432/resq_db` | **Critical (Secret)** | Must never be committed to source control. Managed via secret manager. |
| `SECRET_KEY` | JWT signing secret key | `[REDACTED — 64-BYTE HIGH-ENTROPY SECRET]` | **Critical (Secret)** | Used for HMAC-SHA256 token signature. Rotated periodically. |
| `ALGORITHM` | Cryptographic signing algorithm | `"HS256"` | Medium (System Config) | Standard cryptographic specification. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT token validity lifetime | `60` | Medium (Config) | Token expiration window in minutes. |
| `MODEL_PATH` | Path to trained Keras model file | `"server/app/ai/models/best_food_model_18class.keras"` | Low (Path) | Internal filesystem path to MobileNetV2 weights. |
| `MODEL_METADATA_PATH` | Path to model metadata JSON | `"server/app/ai/models/model_metadata.json"` | Low (Path) | Internal filesystem path to class index mapping. |
| `CORS_ORIGINS` | Allowed frontend origins | `["http://localhost:5173", "http://127.0.0.1:5173"]` | Medium (Security) | Strict CORS whitelist to prevent cross-origin theft. |

---

## 3. Frontend Environment Variables (`food-rescue-frontend/.env`)

| Variable Name | Purpose | Target Service | Security Classification | Required Handling |
|---|---|---|---|---|
| `VITE_API_BASE_URL` | Base HTTP endpoint for backend | `http://localhost:8000/api` | Low (Public Client URL) | Configures Axios base URL for all 28 REST endpoints. |
| `VITE_WS_BASE_URL` | WebSocket base endpoint | `ws://localhost:8000/ws` | Low (Public Client URL) | Enables real-time courier tracking and dispatch. |
| `VITE_GOOGLE_MAPS_API_KEY` | Google Maps JavaScript API Key | Google Cloud Platform | **High (Browser Key)** | Restricted by HTTP Referrer (`*.resq.org`) in GCP Console. **[REDACTED — SENSITIVE]** |
| `VITE_MAP_PROVIDER` | Cartographic map engine selector | `"leaflet"` (options: `"leaflet"`, `"google"`) | Low (Config) | Allows instant toggle between Leaflet (free) and Google Maps. |

---

## 4. Security Verification & Secret Audit Checklist

- **Repository Scan:** Zero plaintext passwords, API keys, or JWT secrets were detected in any committed `.js`, `.jsx`, `.py`, or `.json` file.
- **Git Ignore Verification:** `food-rescue-frontend/.gitignore` and `server/.gitignore` correctly specify `.env`, `.env.local`, `*.keras`, and `__pycache__/`.
- **Database Hardening:** PostgreSQL connection string requires credentials and is not exposed over public interfaces.
- **Token Redaction:** All audit outputs, PDF documents, and markdown logs explicitly substitute sensitive values with `[REDACTED — SENSITIVE]`.

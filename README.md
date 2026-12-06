# ResQFood — AI-Powered Food Rescue Platform

Full-stack food rescue coordination platform connecting **Donors**, **NGOs**, **Volunteers**, and **Platform Administrators** with AI food classification, freshness decay modeling, geospatial matching, OTP + Proof-of-Delivery verification, real-time GPS tracking, and CSR 80G impact certificates.

---

## Project Structure

```text
res-q-code/
├── frontend/          # React 19 + Vite + Tailwind CSS web application
│   ├── public/
│   ├── src/           # Pages (admin, auth, donor, ngo, volunteer), components, hooks, services
│   └── package.json
├── backend/           # FastAPI + SQLAlchemy + PostgreSQL + Keras AI backend
│   ├── app/
│   │   ├── ai/        # Food classifier, freshness estimator, and Keras model weights
│   │   ├── models/    # SQLAlchemy ORM models (user, donation, notification, audit_log)
│   │   ├── routes/    # REST API routers (auth, donations, ngo, volunteer, admin, ai, geocoding, uploads, certificates)
│   │   ├── schemas/   # Pydantic request/response schemas
│   │   └── utils/     # Security (JWT/bcrypt), audit logger, notifications, background worker
│   ├── uploads/       # Runtime donation & PoD image storage (gitignored)
│   ├── .env.example   # Backend environment template
│   ├── requirements.txt
│   └── run.py
├── tests/             # End-to-end API tests & Selenium live walkthrough scripts
│   ├── e2e/
│   └── live/
├── scripts/           # Utility scripts for reports, audit PDFs, diagrams, and screenshots
│   ├── audit/
│   ├── media/
│   └── reports/
├── docs/              # Architecture reviews, inventories, project reports, and guidelines
│   ├── architecture/
│   ├── guidelines/
│   └── reports/
├── assets/            # Diagrams, screenshots, logos, and recorded demo video
│   ├── diagrams/
│   ├── logos/
│   ├── screenshots/
│   └── videos/
└── archive/           # Archived duplicates, drafts, and backup files
```

---

## Running the Application

### Prerequisites
- **Python 3.11+** (with PostgreSQL running locally)
- **Node.js 18+** and **npm**

### 1. Backend Setup & Run (`backend/`)
1. Configure environment variables:
   ```bash
   cd backend
   cp .env.example .env
   ```
   Update `DATABASE_URL` and settings in `backend/.env` as needed (`PORT=8000`, `CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173`).
2. Install dependencies and start the FastAPI server:
   ```bash
   cd backend
   pip install -r requirements.txt
   python run.py
   ```
   - API URL: `http://127.0.0.1:8000`
   - Health check: `http://127.0.0.1:8000/api/health`
   - Swagger Docs: `http://127.0.0.1:8000/docs`

### 2. Frontend Setup & Run (`frontend/`)
```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```
- Web App URL: `http://127.0.0.1:5173`
- Production build:
  ```bash
  cd frontend
  npm run build
  ```

---

## Running Tests & Utility Scripts

From the repository root:

```bash
# End-to-end FastAPI + PostgreSQL API tests
python tests/e2e/test_all_features_e2e.py
python tests/e2e/test_geocoding_and_tracking.py

# Regenerate architecture diagrams or PDF/DOCX reports
python scripts/audit/generate_diagrams.py
python scripts/audit/build_complete_audit_pdf.py
```

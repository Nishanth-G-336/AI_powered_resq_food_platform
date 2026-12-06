# ResQ Database Schema Reference & Data Architecture

**Audit Date:** November 26, 2026  
**Auditor:** Senior Database Architect & Full-Stack Lead  
**Scope:** Complete physical schema audit of PostgreSQL 18 (`resq_db`), SQLAlchemy ORM models, migration history, and PostGIS geospatial roadmap.

---

## 1. Executive Database Summary

Between November 6, 2026 and November 26, 2026 (Phases 0 through 8), ResQ underwent a complete database transformation:
- **Baseline (Nov 6):** 100% in-memory JavaScript mock arrays (`MOCK_DONATIONS`, `MOCK_NGO_HISTORY`, etc.) that reset on browser reload, with zero ACID guarantees and no relational integrity.
- **Current State (Nov 26):** Production-grade **PostgreSQL 18** relational database (`resq_db`) hosted at `127.0.0.1:5432`, managed via **SQLAlchemy 2.0+** ORM models and Alembic migrations, featuring connection pooling, foreign key constraints, composite indexing, and strict ACID transaction semantics.

---

## 2. Active PostgreSQL Physical Schema

The production database currently comprises three core relational tables and system catalogs:

```text
+-----------------------------------------------------------------------------------+
|                                 resq_db (PostgreSQL 18)                           |
+-----------------------------------------------------------------------------------+
                                          |
        +---------------------------------+---------------------------------+
        |                                 |                                 |
+-------v-------+                 +-------v-------+                 +-------v-------+
|     users     | 1             * |   donations   | 1             * |  audit_logs   |
+---------------+-----------------+---------------+-----------------+---------------+
| id (PK)       |                 | id (PK)       |                 | id (PK)       |
| email (UQ)    |                 | donor_id (FK) |                 | user_id (FK)  |
| password_hash |                 | food_name     |                 | action        |
| role          |                 | food_category |                 | resource_type |
| full_name     |                 | quantity      |                 | resource_id   |
| phone_number  |                 | unit          |                 | details (JSON)|
| org_name      |                 | status        |                 | timestamp     |
| is_active     |                 | freshness_scr |                 +---------------+
| created_at    |                 | urgency_score |
+---------------+                 | pickup_lat    |
                                  | pickup_lon    |
                                  | assigned_ngo  |
                                  | assigned_vol  |
                                  | created_at    |
                                  +---------------+
```

---

## 3. Detailed Table Specifications

### 3.1 `users` Table (Authentication & RBAC)

Stores user credentials, organizational metadata, and role assignments across all four platform personas (`donor`, `ngo`, `volunteer`, `admin`).

| Column Name | Data Type | Constraints | Default | Description |
|---|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY`, `AUTO_INCREMENT` | `nextval()` | Unique internal user identifier. |
| `email` | `VARCHAR(255)` | `UNIQUE`, `NOT NULL`, `INDEXED` | None | User email address used for login and notifications. |
| `hashed_password` | `VARCHAR(255)` | `NOT NULL` | None | Salted Bcrypt password hash (12 work factor rounds). |
| `role` | `VARCHAR(50)` | `NOT NULL`, `INDEXED` | `'donor'` | Role identifier: `'donor'`, `'ngo'`, `'volunteer'`, `'admin'`. |
| `full_name` | `VARCHAR(150)` | `NOT NULL` | None | Legal name of user or primary representative. |
| `phone_number` | `VARCHAR(30)` | `NULLABLE` | `NULL` | Primary contact number for courier coordination. |
| `organization_name`| `VARCHAR(200)`| `NULLABLE` | `NULL` | Registered entity name for NGO or corporate donor. |
| `is_active` | `BOOLEAN` | `NOT NULL` | `TRUE` | Account active flag for administrative lockouts. |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | `CURRENT_TIMESTAMP` | Account creation audit timestamp. |

---

### 3.2 `donations` Table (Core Rescue Lifecycle)

Manages food rescue postings from initial submission through AI inference, NGO matching, courier assignment, transit, and delivery.

| Column Name | Data Type | Constraints | Default | Description |
|---|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY`, `AUTO_INCREMENT` | `nextval()` | Unique donation tracking identifier. |
| `donor_id` | `INTEGER` | `FOREIGN KEY (users.id)`, `NOT NULL` | None | User ID of the posting food donor. |
| `food_name` | `VARCHAR(150)` | `NOT NULL` | None | Donor-provided description or dish name. |
| `food_category` | `VARCHAR(100)` | `NOT NULL` | None | Model-suggested / donor-confirmed 18-class category. |
| `quantity` | `NUMERIC(10,2)` | `NOT NULL` | None | Food volume or weight. |
| `unit` | `VARCHAR(20)` | `NOT NULL` | `'kg'` | Measurement unit (`'kg'`, `'meals'`, `'packets'`, `'servings'`). |
| `prepared_time` | `TIMESTAMPTZ` | `NOT NULL` | `CURRENT_TIMESTAMP` | Timestamp when food was cooked/prepared. |
| `expiry_time` | `TIMESTAMPTZ` | `NOT NULL` | None | Calculated safety threshold timestamp. |
| `status` | `VARCHAR(50)` | `NOT NULL`, `INDEXED` | `'PENDING'` | Lifecycle state: `PENDING`, `MATCHED`, `ACCEPTED`, `IN_TRANSIT`, `DELIVERED`, `REJECTED`, `CANCELLED`. |
| `freshness_score` | `NUMERIC(5,2)` | `NOT NULL` | `85.0` | Output from kinetic freshness decay model (0.0 to 100.0). |
| `urgency_score` | `INTEGER` | `NOT NULL` | `50` | Dynamic priority score (35 to 99) driving triage dispatch. |
| `pickup_address` | `TEXT` | `NOT NULL` | None | Physical address for food collection. |
| `latitude` | `NUMERIC(9,6)` | `NULLABLE` | `NULL` | Geocoded latitude coordinate of pickup site. |
| `longitude` | `NUMERIC(9,6)` | `NULLABLE` | `NULL` | Geocoded longitude coordinate of pickup site. |
| `assigned_ngo_id` | `INTEGER` | `FOREIGN KEY (users.id)`, `NULLABLE` | `NULL` | User ID of matched/accepting NGO. |
| `assigned_volunteer_id`| `INTEGER` | `FOREIGN KEY (users.id)`, `NULLABLE` | `NULL` | User ID of assigned volunteer driver. |
| `image_url` | `VARCHAR(500)` | `NULLABLE` | `NULL` | Storage path or CDN URL for food photo. |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | `CURRENT_TIMESTAMP` | Post creation timestamp. |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | `CURRENT_TIMESTAMP` | State transition audit timestamp. |

---

### 3.3 `audit_logs` Table (Immutable Compliance Trail)

Records high-severity operational events, role switches, donation status transitions, and administrative overrides.

| Column Name | Data Type | Constraints | Default | Description |
|---|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY`, `AUTO_INCREMENT` | `nextval()` | Unique audit event log sequence ID. |
| `user_id` | `INTEGER` | `FOREIGN KEY (users.id)`, `NULLABLE` | `NULL` | User initiating the recorded action. |
| `action` | `VARCHAR(100)` | `NOT NULL`, `INDEXED` | None | Event name (`DONATION_CREATED`, `MATCH_ACCEPTED`, `DELIVERY_COMPLETED`, `DONATION_CANCELLED`). |
| `resource_type` | `VARCHAR(50)` | `NOT NULL` | None | Affected entity (`donation`, `user`, `system`). |
| `resource_id` | `INTEGER` | `NULLABLE` | `NULL` | Primary key of affected resource. |
| `details` | `JSONB` | `NOT NULL` | `'{}'::jsonb` | Structured JSON payload recording state diffs or metadata. |
| `timestamp` | `TIMESTAMPTZ` | `NOT NULL` | `CURRENT_TIMESTAMP` | High-precision audit event timestamp. |

---

## 4. Database Connection & Pooling Architecture

Database connectivity is managed via SQLAlchemy 2.0 engine in `server/app/core/database.py`:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "postgresql://postgres:[REDACTED]@127.0.0.1:5432/resq_db"

engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_timeout=30,
    pool_pre_ping=True,  # Proactively discards stale connections
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

---

## 5. PostGIS Geospatial Extension Roadmap

To support dynamic radius expansion (5km $\rightarrow$ 15km $\rightarrow$ 25km) at scale, the database will migrate pickup coordinates to PostGIS geometry columns:

```sql
-- 1. Enable PostGIS Extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- 2. Add Native Geospatial Point Column to Donations
ALTER TABLE donations ADD COLUMN geom_location GEOMETRY(Point, 4326);

-- 3. Populate Geometry from Lat/Lon
UPDATE donations 
SET geom_location = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)
WHERE latitude IS NOT NULL AND longitude IS NOT NULL;

-- 4. Create High-Performance Spatial GiST Index
CREATE INDEX idx_donations_spatial_gist ON donations USING GIST (geom_location);

-- 5. Multi-Tier Radius Haversine / Spatial Query
SELECT id, food_name, ST_DistanceSphere(geom_location, ST_SetSRID(ST_MakePoint(:ngo_lon, :ngo_lat), 4326)) / 1000.0 AS distance_km
FROM donations
WHERE status = 'PENDING'
  AND ST_DWithin(geom_location::geography, ST_SetSRID(ST_MakePoint(:ngo_lon, :ngo_lat), 4326)::geography, :search_radius_meters)
ORDER BY urgency_score DESC, distance_km ASC;
```

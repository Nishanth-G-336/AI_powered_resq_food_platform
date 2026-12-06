# ResQ Future Development Roadmap & Engineering Blueprint

**Audit Date:** November 26, 2026  
**Auditor:** Senior Software Architect & Technical Lead  
**Planning Horizon:** 4 Strategic Implementation Sprints (Phases 9 through 12)

---

## 1. Executive Summary & Missing Submodules

Following the successful completion of Phases 0 through 8 (delivering PostgreSQL 18 persistence, 28 FastAPI endpoints, 18-class MobileNetV2 DL inference, and the hybrid freshness engine), this blueprint addresses the specific real-world logistics submodules identified by leadership:

1. **Live GPS Map Tracking Integration (Google Maps & Leaflet).**
2. **Dynamic Multi-Tier Haversine Radius Expansion (5km $\rightarrow$ 15km $\rightarrow$ 25km).**
3. **Automated NGO Rerouting on Rejection or Inactivity Timeout.**
4. **Donor Mid-Process Cancellation & Resiliency Workflow.**

---

## 2. Submodule Specifications & Architectural Solutions

### 2.1 Submodule 1: Live GPS Map Tracking (Google Maps & Leaflet)

- **Problem Statement:** Current volunteer courier tracking in `MapView.jsx` utilizes an SVG cartographic canvas. While aesthetically pleasing, it lacks real-world street maps, live GPS coordinate tracking, and dynamic routing.
- **Architectural Solution:**
  1. *Dual-Provider Map Engine:* Implement **Leaflet + OpenStreetMap (OSM)** as the open-source, cost-free default baseline requiring zero credit card or API keys.
  2. *Enterprise Google Maps Fallback:* Enable dynamic switching to the Google Maps JavaScript API SDK when `VITE_GOOGLE_MAPS_API_KEY` is present in the environment.
  3. *Browser Geolocation Streaming:* Volunteer client utilizes `navigator.geolocation.watchPosition` with high accuracy enabled to publish courier coordinates every 5 seconds to the backend via WebSocket or `POST /api/volunteer/location`.
- **Target Files:** `src/components/volunteer/MapView.jsx`, `src/components/volunteer/LiveTracker.jsx`, `server/app/routers/volunteer.py`.
- **Dependencies:** `leaflet`, `react-leaflet`, `@react-google-maps/api`.

---

### 2.2 Submodule 2: Dynamic Multi-Tier Radius Expansion for NGO Matching

- **Problem Statement:** In suburban or low-density donation zones, searching within a static 5 km radius often yields zero available NGOs, leaving urgent perishable food unmatched until it spoils.
- **Architectural Solution:**
  - Implement an automated multi-tier spatial search algorithm utilizing Haversine distance calculations:
    - **Tier 1 (Immediate Local):** Search radius = **5 km**. Priority window: $t = 0$ to $t = 15\text{ minutes}$.
    - **Tier 2 (Expanded Urban Zone):** If no NGO accepts within 15 minutes, expand radius by **+10 km** to **15 km**. Broadcast alerts to tier-2 NGO partners.
    - **Tier 3 (Regional Emergency Hub):** If still unaccepted after 30 minutes, expand radius to **25 km** or auto-flag to municipal food bank central shelters.
- **Mathematical Haversine Formula:**
  $$\Delta \sigma = 2 \arcsin \sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)}$$
  $$d = R \cdot \Delta \sigma \quad (R = 6371\text{ km})$$
- **Target Files:** `server/app/services/matching_service.py`, `server/app/routers/ngo.py`, `server/app/models/donation.py`.

---

### 2.3 Submodule 3: Intelligent Auto-Rerouting on NGO Rejection or Inactivity

- **Problem Statement:** If the primary matched NGO explicitly rejects the donation or fails to respond within a defined timeout (e.g., 20 minutes), the donation stalls in limbo, risking spoilage.
- **Architectural Solution:**
  1. *Candidate Ranking Queue:* When a donation is created, the backend ranks the top 3 closest compatible NGOs (`candidate_ngo_ids = [NGO_A, NGO_B, NGO_C]`).
  2. *Automatic Failover on Reject:* If `NGO_A` calls `POST /api/ngo/donations/{id}/reject`, the system automatically transitions the donation back to `MATCHED` with `assigned_ngo_id = NGO_B`, emitting a WebSocket alert to `NGO_B`.
  3. *Inactivity Dead-Letter Queue:* A periodic background Celery / asyncio worker checks unaccepted donations older than 20 minutes and triggers automatic rerouting to candidate #2.
  4. *Audit Logging:* Every reroute event is immutably logged in `audit_logs` with reason code (`REJECTED_BY_NGO` or `TIMEOUT_EXPIRATION`).
- **Target Files:** `server/app/routers/ngo.py`, `server/app/services/dispatch_worker.py`.

---

### 2.4 Submodule 4: Donor Mid-Process Cancellation & Resiliency Workflow

- **Problem Statement:** If a donor's food is spoiled, compromised, or collected out-of-band before courier pickup, the donor must be able to cancel the mission cleanly without stranding couriers or corrupting state.
- **Architectural Solution:**
  1. *Dedicated Cancellation Route:* `POST /api/donations/{id}/cancel` accessible by the posting donor or admin.
  2. *State-Aware Cancellation Rules:*
     - *If PENDING or MATCHED:* Immediate cancellation allowed with zero friction; status transitions to `CANCELLED`.
     - *If ACCEPTED (Volunteer en route):* Cancellation triggers automated push notification and SMS alert to courier; volunteer's active mission clears and driver returns to available pool.
     - *If IN_TRANSIT (Courier already picked up food):* Cancellation is blocked by default; requires administrative or direct support coordination.
  3. *Audit Trail & Reason Code:* Cancellation dialog prompts donor for reason (`Food Compromised`, `Picked Up Directly`, `Quantity Error`) and records it in `audit_logs`.
- **Target Files:** `src/pages/donor/DonationDetailPage.jsx`, `server/app/routers/donations.py`.

---

## 3. Implementation Sprints & Roadmap Schedule

```text
+-----------------------------------------------------------------------------------+
| PHASE 9: SPRINT 1 (Weeks 1-2) — Advanced Geospatial & Radius Expansion            |
| • Implement Haversine + PostGIS ST_DWithin query logic in FastAPI                 |
| • Add 5km -> 15km -> 25km dynamic expansion scheduler worker                      |
| • Update NGO Matched Donations UI to display search radius badge                  |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
| PHASE 10: SPRINT 2 (Weeks 3-4) — Live GPS Mapping & Route Guidance                |
| • Integrate Leaflet + OSM in MapView.jsx with Google Maps API key fallback        |
| • Add browser geolocation watchPosition streaming for couriers                    |
| • Render live vehicle icon and animated route Polyline on map                     |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
| PHASE 11: SPRINT 3 (Weeks 5-6) — Auto-Reroute & Resiliency Workflow               |
| • Implement candidate NGO ranking queue on donation posting                       |
| • Add automated reroute trigger on NGO rejection or 20-min timeout                |
| • Implement POST /api/donations/{id}/cancel with courier notification hooks       |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
| PHASE 12: SPRINT 4 (Weeks 7-8) — Production Cloud Hardening & IoT Integration     |
| • Deploy Docker Compose stack on AWS ECS / DigitalOcean Kubernetes                |
| • Integrate Celery + Redis for asynchronous background tasks & notifications      |
| • Configure Prometheus metrics and Grafana operational dashboards                 |
+-----------------------------------------------------------------------------------+
```

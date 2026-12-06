# -*- coding: utf-8 -*-
"""
generate_diagrams.py - High-Resolution Technical Architectural Diagrams for ResQ Food Platform.
Reflects complete implementation across Phase 0 through Phase 8:
- FastAPI + PostgreSQL backend
- React 19 Frontend (Donor, NGO, Volunteer, Admin)
- 18-Class MobileNetV2 Keras Model
- Hybrid Freshness & Kinetic Decay Engine
- Geospatial Multi-Tier Radius Expansion (5km -> 15km -> 25km)
- 5-Stage State Machine with Failover Reroute & Cancellation
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
os.environ['MPLCONFIGDIR'] = os.path.dirname(os.path.abspath(__file__))
out_dir = os.path.join(root_dir, 'assets', 'diagrams')
os.makedirs(out_dir, exist_ok=True)

# -----------------------------------------------------------------------------
# 1. System Architecture Diagram
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10.5, 6.5), dpi=300)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

ax.add_patch(patches.Rectangle((0, 0), 100, 100, facecolor='#f8fafc', edgecolor='#cbd5e1', linewidth=1.5, zorder=0))
ax.text(50, 96, 'ResQ: Production System & Cloud Architecture (FastAPI + React 19 + AI)', ha='center', va='center', fontsize=14, fontweight='bold', color='#0f172a')

# Tier 1: Client Portals
ax.add_patch(patches.FancyBboxPatch((3, 73), 94, 18, boxstyle="round,pad=0.8", facecolor='#e2e8f0', edgecolor='#94a3b8', linewidth=1))
ax.text(6, 88, 'CLIENT PRESENTATION TIER (React 19 + Tailwind CSS + Vite 8)', fontsize=8.5, fontweight='bold', color='#334155')

clients = [
    (5, 75, 21, 10, 'Donor Portal (/donor)\nPost Food, AI Suggest,\nFreshness Triage Card', '#10b981', 'white'),
    (28, 75, 21, 10, 'NGO Portal (/ngo)\nMatches, Radius Filter,\nClaim & History', '#3b82f6', 'white'),
    (51, 75, 21, 10, 'Volunteer (/volunteer)\n3-Stage Stepper,\nCartographic MapView', '#f59e0b', 'white'),
    (74, 75, 21, 10, 'Admin Console (/admin)\nAudit Trail, User Control,\nSystem Diagnostics', '#8b5cf6', 'white')
]
for x, y, w, h, text, bg, fg in clients:
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", facecolor=bg, edgecolor='#0f172a', linewidth=0.8))
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=7, fontweight='bold', color=fg)

# Tier 2: API Gateway & Services
ax.add_patch(patches.FancyBboxPatch((5, 48), 90, 19, boxstyle="round,pad=0.8", facecolor='#0f172a', edgecolor='#1e293b', linewidth=1))
ax.text(50, 63, 'FASTAPI ASYNCHRONOUS BACKEND SERVICES (Python 3.13 / Uvicorn / Pydantic v2)', ha='center', va='center', fontsize=9, fontweight='bold', color='#38bdf8')
ax.text(50, 58.5, 'JWT Bearer Auth Guards • CORS • Lifespan Prewarming • Haversine Radius Engine • State Machines', ha='center', va='center', fontsize=7.2, color='#cbd5e1')

services = [
    (7, 49.5, 16.5, 7, 'Auth & RBAC\n(Bcrypt / JWT)', '#1e293b', '#e2e8f0'),
    (25, 49.5, 16.5, 7, 'Donations API\n(/api/donations)', '#065f46', '#a7f3d0'),
    (43, 49.5, 16.5, 7, 'NGO Dispatch\n(Claims & History)', '#1e40af', '#bfdbfe'),
    (61, 49.5, 16.5, 7, 'Volunteer API\n(3-Stage Stepper)', '#92400e', '#fde68a'),
    (79, 49.5, 14.5, 7, 'Admin API\n(Audit & Metrics)', '#5b21b6', '#ddd6fe')
]
for x, y, w, h, text, bg, fg in services:
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3", facecolor=bg, edgecolor='#475569', linewidth=0.7))
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=6.5, fontweight='bold', color=fg)

# Connecting arrows
ax.annotate('', xy=(50, 68), xytext=(50, 73), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle='<->', lw=2))

# Tier 3: AI Inference & Data Storage
tier3 = [
    (6, 6, 28, 36, 'DATABASE TIER (PostgreSQL 18)\n\n• resq_db on 127.0.0.1:5432\n• SQLAlchemy 2.0 ORM Engine\n• Connection Pooling (size=10, max_overflow=20)\n• donations table (16 active columns)\n• users table (RBAC credentials)\n• audit_logs table (platform history)', '#0284c7'),
    (37, 6, 31, 36, 'AI SUBSYSTEM: TWO-STAGE PIPELINE\n\n1. 18-Class MobileNetV2 DL Classifier\n   • Input: (None, 224, 224, 3) RGB\n   • Zero-padding aspect-ratio preserve\n   • Preloaded singleton in FastAPI lifespan\n   • Suggested class & top alternatives\n\n2. Hybrid Freshness Decay Engine\n   • 3 Perishability Tiers (6h / 14h / 36h)\n   • Storage modifiers (refrig 0.35x, ambient 1.0x)\n   • Safe window calculation & urgency score', '#7c3aed'),
    (71, 6, 24, 36, 'LOGISTICS & RESILIENCE\n\n• Multi-Tier Radius Expansion\n  (5 km -> 15 km -> 25 km)\n• Auto-Reroute on NGO decline\n• Donor cancellation state lifecycle\n• Cartographic MapView & live GPS\n• Emergency unassign failover', '#059669')
]

for x, y, w, h, text, bg in tier3:
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", facecolor=bg, edgecolor='#0f172a', linewidth=0.8))
    ax.text(x + 2, y + h - 3, text, ha='left', va='top', fontsize=6.8, fontweight='bold', color='white')
    ax.annotate('', xy=(x + w/2, 42), xytext=(x + w/2, 48), arrowprops=dict(facecolor='#475569', edgecolor='#475569', arrowstyle='<->', lw=1.5))

plt.tight_layout()
plt.savefig(os.path.join(out_dir, 'diagram_system_architecture.png'), dpi=300)
plt.close()
print('1. System Architecture Diagram created.')

# -----------------------------------------------------------------------------
# 2. Data Flow & State Machine Diagram
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10.5, 6.5), dpi=300)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

ax.add_patch(patches.Rectangle((0, 0), 100, 100, facecolor='#f8fafc', edgecolor='#cbd5e1', linewidth=1.5, zorder=0))
ax.text(50, 96, 'ResQ: Comprehensive Food Rescue State Machine & Failover Lifecycle', ha='center', va='center', fontsize=13.5, fontweight='bold', color='#0f172a')

steps = [
    (4, 68, 27, 20, '1. DONOR LISTING\n- Photo upload & category inference\n- Donor confirms food category\n- Thermal storage & cook time inputs\n- Freshness calculated (0-100%)\n- Status: POSTED', '#10b981'),
    (36, 68, 27, 20, '2. NGO MATCHING\n- Haversine distance & urgency ranking\n- Multi-tier search (5km -> 15km)\n- Action: ACCEPT MATCH\n- Status: MATCHED\n- Failover: REJECT -> Auto-Reroute', '#3b82f6'),
    (68, 68, 28, 20, '3. VOLUNTEER ASSIGNMENT\n- Proximity scan (<5km couriers)\n- Mission card alert with ETA\n- Action: ACCEPT PICKUP\n- Status: ASSIGNED\n- Stage: ASSIGNED', '#f59e0b'),
    (68, 16, 28, 22, '4. PICKUP IN-TRANSIT\n- Volunteer drives to Donor premise\n- Visual freshness & temperature check\n- Action: CONFIRM PICKUP\n- Status: PICKED_UP\n- Stage: PICKED_UP', '#d97706'),
    (36, 16, 27, 22, '5. NGO DELIVERY\n- Volunteer drives to NGO shelter\n- Handover & digital verification\n- Action: CONFIRM DELIVERY\n- Status: DELIVERED\n- Stage: DELIVERED', '#059669'),
    (4, 16, 27, 22, '6. AUDIT & IMPACT\n- Meals logged in NGO history\n- Volunteer delivery count incremented\n- Admin audit log entry committed\n- Landfill methane avoidance logged', '#475569')
]

for x, y, w, h, text, bg in steps:
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", facecolor=bg, edgecolor='#0f172a', linewidth=0.8))
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=7.2, fontweight='bold', color='white')

# Forward arrows
ax.annotate('', xy=(36, 78), xytext=(31, 78), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle='->', lw=2.5))
ax.annotate('', xy=(68, 78), xytext=(63, 78), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle='->', lw=2.5))
ax.annotate('', xy=(82, 38), xytext=(82, 68), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle='->', lw=2.5))
ax.annotate('', xy=(63, 27), xytext=(68, 27), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle='->', lw=2.5))
ax.annotate('', xy=(31, 27), xytext=(36, 27), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle='->', lw=2.5))

# Failover & Cancellation Box
ax.add_patch(patches.FancyBboxPatch((24, 43), 52, 18, boxstyle="round,pad=0.5", facecolor='#fef2f2', edgecolor='#ef4444', linewidth=1.2, linestyle='--'))
ax.text(50, 56, 'FAILOVER & EXCEPTION HANDLING BRANCHES', ha='center', va='center', fontsize=8, fontweight='bold', color='#b91c1c')
ax.text(50, 49, '• NGO Rejection: Auto-reroutes to next nearest candidate in expanded radius\n• Donor Cancellation: POST /api/donations/{id}/cancel aborts active mission\n• In-Transit Exception: Courier unassigns -> reverts to MATCHED for re-dispatch', ha='center', va='center', fontsize=6.8, color='#7f1d1d')

plt.tight_layout()
plt.savefig(os.path.join(out_dir, 'diagram_data_flow_state_machine.png'), dpi=300)
plt.close()
print('2. Data Flow State Machine Diagram created.')

# -----------------------------------------------------------------------------
# 3. AI Two-Stage Pipeline Diagram
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10.5, 6.5), dpi=300)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

ax.add_patch(patches.Rectangle((0, 0), 100, 100, facecolor='#f8fafc', edgecolor='#cbd5e1', linewidth=1.5, zorder=0))
ax.text(50, 96, 'ResQ: Two-Stage AI Subsystem (Deep Learning Vision + Kinetic Freshness)', ha='center', va='center', fontsize=13.5, fontweight='bold', color='#0f172a')

ai_boxes = [
    (3, 52, 21, 38, 'STAGE 1A: PREPROCESSING\n\n• Input: Food Photo (<=10MB)\n• Aspect-Ratio Preserving\n  Padding to 224x224 RGB\n• MobileNetV2 Normalization:\n  (pixel / 127.5) - 1.0\n• In-memory stream validation', '#4338ca'),
    (27, 52, 21, 38, 'STAGE 1B: 18-CLASS CNN\n\n• best_food_model_18class.keras\n• Input: (None, 224, 224, 3)\n• Output: (None, 18) Softmax\n• Prewarmed Singleton Model\n• Latency: ~1-2s on CPU\n• 83.19% Test Accuracy', '#6366f1'),
    (51, 52, 21, 38, 'STAGE 1C: SUGGESTION & HITL\n\n• Top Prediction Display\n• Confidence Score (%)\n• Top Alternative Matches\n• Strict Closed-Set Notice\n• Human-in-the-Loop Guard:\n  Donor MUST confirm/change', '#8b5cf6'),
    (75, 52, 22, 38, 'STAGE 1D: CONFIRMATION\n\n• 18-Class Manual Selector\n• "Other / Not Listed" Input\n• Separated DB Storage:\n  - food_type: Donor Confirmed\n  - predicted_category: AI\n• NGO/Admin see confirmed', '#a855f7'),

    (3, 6, 21, 38, 'STAGE 2A: PERISHABILITY\n\n• 3 Perishability Tiers:\n  - High: Gravy, Paneer, Rice (6h)\n  - Medium: Breads, Steamed (14h)\n  - Low: Dry, Fried Snacks (36h)\n• Ingredient-based heuristics', '#047857'),
    (27, 6, 21, 38, 'STAGE 2B: STORAGE FACTOR\n\n• Thermal Environment:\n  - Ambient (25°C): 1.0x rate\n  - Refrig (<=4°C): 0.35x decay\n    (~2.85x window extension)\n  - Hot Insulated (>=60°C): 0.50x\n• T_effective = T_base / Mod', '#059669'),
    (51, 6, 21, 38, 'STAGE 2C: KINETIC DECAY\n\n• Elapsed Cooking Time (h)\n• decay = t_elapsed / T_eff\n• Score = (1 - decay^1.15) * 100\n• Stated Expiry Cross-Check\n• Safe Window = T_eff - t_elapsed', '#10b981'),
    (75, 6, 22, 38, 'STAGE 2D: DISPATCH TRIAGE\n\n• Logistics Urgency Ranking:\n  - Critical (95): Window <=2h\n  - High (85): Window <=4h\n  - Medium (65): Window <=8h\n  - Low (35): Stable Goods\n• Mandatory Safety Notice', '#0f766e')
]

for x, y, w, h, text, bg in ai_boxes:
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", facecolor=bg, edgecolor='#0f172a', linewidth=0.8))
    ax.text(x + 1.5, y + h - 2.5, text, ha='left', va='top', fontsize=6.5, fontweight='bold', color='white')

# Horizontal arrows
ax.annotate('', xy=(26, 71), xytext=(24, 71), arrowprops=dict(facecolor='#475569', edgecolor='#475569', arrowstyle='->', lw=2))
ax.annotate('', xy=(50, 71), xytext=(48, 71), arrowprops=dict(facecolor='#475569', edgecolor='#475569', arrowstyle='->', lw=2))
ax.annotate('', xy=(74, 71), xytext=(72, 71), arrowprops=dict(facecolor='#475569', edgecolor='#475569', arrowstyle='->', lw=2))

ax.annotate('', xy=(26, 25), xytext=(24, 25), arrowprops=dict(facecolor='#475569', edgecolor='#475569', arrowstyle='->', lw=2))
ax.annotate('', xy=(50, 25), xytext=(48, 25), arrowprops=dict(facecolor='#475569', edgecolor='#475569', arrowstyle='->', lw=2))
ax.annotate('', xy=(74, 25), xytext=(72, 25), arrowprops=dict(facecolor='#475569', edgecolor='#475569', arrowstyle='->', lw=2))

# Connecting downward arrow from Stage 1 to Stage 2
ax.annotate('', xy=(13, 44), xytext=(13, 52), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle='->', lw=2.5))
ax.text(14, 48, 'Confirmed Food Type Feeds Perishability Engine', fontsize=7, fontweight='bold', color='#0284c7')

plt.tight_layout()
plt.savefig(os.path.join(out_dir, 'diagram_ai_pipeline.png'), dpi=300)
plt.close()
print('3. AI Two-Stage Pipeline Diagram created.')

# -----------------------------------------------------------------------------
# 4. Multi-Tier Radius Expansion & Dispatch Diagram
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10.5, 6), dpi=300)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

ax.add_patch(patches.Rectangle((0, 0), 100, 100, facecolor='#f8fafc', edgecolor='#cbd5e1', linewidth=1.5, zorder=0))
ax.text(50, 95, 'ResQ: Multi-Tier Geospatial Radius Expansion (5 km -> 15 km -> 25 km)', ha='center', va='center', fontsize=13.5, fontweight='bold', color='#0f172a')

center = (25, 45)
ax.add_patch(patches.Circle(center, 38, facecolor='#f1f5f9', edgecolor='#cbd5e1', linewidth=1.5))
ax.add_patch(patches.Circle(center, 26, facecolor='#e2e8f0', edgecolor='#94a3b8', linestyle='--', linewidth=1.2))
ax.add_patch(patches.Circle(center, 14, facecolor='#0f172a', edgecolor='#38bdf8', linewidth=1.5))

ax.plot(25, 45, marker='*', markersize=14, color='#10b981')
ax.text(25, 41, 'DONOR PREMISE', ha='center', fontsize=7, fontweight='bold', color='#10b981')

# Tiers on circle
ax.text(25, 54, 'Tier 1 (5 km)\nFastest Triage', ha='center', fontsize=6, fontweight='bold', color='#38bdf8')
ax.text(25, 66, 'Tier 2 (+10 km = 15 km)\nSuburban Relief Net', ha='center', fontsize=6, fontweight='bold', color='#64748b')
ax.text(25, 78, 'Tier 3 (25 km)\nRegional Food Banks', ha='center', fontsize=6, fontweight='bold', color='#475569')

# Candidate NGOs
ax.plot(29, 52, marker='s', markersize=9, color='#3b82f6')
ax.text(29, 55, 'NGO 1: Hope Foundation (3.2 km)', fontsize=5.8, fontweight='bold', color='#1e40af')

ax.plot(38, 64, marker='s', markersize=9, color='#8b5cf6')
ax.text(38, 67, 'NGO 2: Akshaya Patra Hub (12.4 km)', fontsize=5.8, fontweight='bold', color='#5b21b6')

ax.plot(48, 76, marker='s', markersize=9, color='#d97706')
ax.text(48, 79, 'NGO 3: Regional Hunger Shelter (22.1 km)', fontsize=5.8, fontweight='bold', color='#92400e')

radius_steps = [
    (52, 68, 44, 22, 'TIER 1: IMMEDIATE LOCAL SCAN (0 - 5 km)\n• Initiated immediately upon donation posting\n• Prioritizes walk-in and local community kitchens\n• Minimum transit time (<15 mins) preserves maximum freshness\n• Default active dispatch window: 15 minutes', '#0284c7'),
    (52, 42, 44, 22, 'TIER 2: DYNAMIC EXPANSION (+10 km -> 15 km)\n• Triggered if Tier 1 has 0 active NGOs or match declined\n• Broadens perimeter by +10 km to suburban hunger relief shelters\n• Haversine distance recalculation across NGO registry\n• Volunteer courier dispatch activated for motorized transit', '#4f46e5'),
    (52, 16, 44, 22, 'TIER 3: REGIONAL PERIMETER (15 - 25 km)\n• Final fallback tier for large-scale surplus donations (>20 kg)\n• Targets centralized regional food banks with cold storage\n• Cross-referenced with food computed safe_window_hours\n• If food window < 2h, Tier 3 is restricted to prevent in-transit spoilage', '#059669')
]

for x, y, w, h, text, bg in radius_steps:
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", facecolor=bg, edgecolor='#0f172a', linewidth=0.8))
    ax.text(x + 2, y + h - 2.5, text, ha='left', va='top', fontsize=6.8, fontweight='bold', color='white')

plt.tight_layout()
plt.savefig(os.path.join(out_dir, 'diagram_nearest_neighbor_dispatch.png'), dpi=300)
plt.close()
print('4. Multi-Tier Radius Expansion Diagram created.')

# -----------------------------------------------------------------------------
# 5. Database ER Diagram
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10.5, 6.5), dpi=300)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

ax.add_patch(patches.Rectangle((0, 0), 100, 100, facecolor='#f8fafc', edgecolor='#cbd5e1', linewidth=1.5, zorder=0))
ax.text(50, 96, 'ResQ: Relational Database Schema & Architecture (PostgreSQL 18)', ha='center', va='center', fontsize=13.5, fontweight='bold', color='#0f172a')

tables = [
    (5, 54, 42, 38, 'users (Authentication & RBAC)\n-----------------------------------------\nPK id                  INTEGER (SERIAL)\n   email               VARCHAR(255) UNIQUE NOT NULL\n   hashed_password     VARCHAR(255) NOT NULL (Bcrypt)\n   role                VARCHAR(50) NOT NULL (Donor/NGO/Vol/Admin)\n   organization_name   VARCHAR(255) NULL\n   phone_number        VARCHAR(50) NULL\n   is_active           BOOLEAN DEFAULT TRUE\n   created_at          TIMESTAMP WITH TIME ZONE\n   updated_at          TIMESTAMP WITH TIME ZONE', '#1e293b'),
    
    (53, 54, 42, 38, 'audit_logs (Administrative Operations)\n-----------------------------------------\nPK id                  INTEGER (SERIAL)\n   action              VARCHAR(100) NOT NULL\n   user_email          VARCHAR(255) NOT NULL\n   details             TEXT NULL (JSON Audit Trail)\n   ip_address          VARCHAR(50) NULL\n   timestamp           TIMESTAMP WITH TIME ZONE\n\nIndexes:\n- idx_audit_timestamp (DESC)\n- idx_audit_user_email', '#475569'),

    (22, 6, 56, 44, 'donations (Core Persistent Rescue Entity)\n-----------------------------------------------------------------\nPK id                  INTEGER (SERIAL)\n   food_type           VARCHAR(255) NOT NULL (Donor-Confirmed Category)\n   quantity            FLOAT NOT NULL (gt: 0)\n   unit                VARCHAR(50) NOT NULL DEFAULT "kg"\n   status              VARCHAR(50) NOT NULL DEFAULT "Posted"\n   pickup_location     VARCHAR(500) NULL\n   expiry_time         TIMESTAMP NULL\n   notes               TEXT NULL (Handling & allergens)\n   image_url           VARCHAR(1000) NULL\n   matched_ngo         VARCHAR(255) NULL\n   assigned_volunteer  VARCHAR(255) NULL\n   predicted_category  VARCHAR(100) NULL (Phase 7 AI Model Suggestion)\n   freshness_estimate  VARCHAR(100) NULL (Phase 8 Kinetic Decay Index)\n   urgency_score       INTEGER NULL (Phase 8 Triage Score 0-100)\n   created_at          TIMESTAMP WITH TIME ZONE DEFAULT NOW()\n   updated_at          TIMESTAMP WITH TIME ZONE', '#065f46')
]

for x, y, w, h, text, bg in tables:
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", facecolor=bg, edgecolor='#0f172a', linewidth=0.8))
    ax.text(x + 2, y + h - 2.5, text, ha='left', va='top', fontsize=6.8, family='monospace', fontweight='bold', color='white')

# Relationships
ax.annotate('', xy=(35, 50), xytext=(25, 54), arrowprops=dict(facecolor='#0284c7', edgecolor='#0284c7', arrowstyle='<|-', lw=2))
ax.text(18, 51, 'Creates Donations', fontsize=7, fontweight='bold', color='#0284c7')

ax.annotate('', xy=(65, 50), xytext=(75, 54), arrowprops=dict(facecolor='#8b5cf6', edgecolor='#8b5cf6', arrowstyle='-|>', lw=2))
ax.text(70, 51, 'Audits System Ops', fontsize=7, fontweight='bold', color='#8b5cf6')

plt.tight_layout()
plt.savefig(os.path.join(out_dir, 'diagram_database_erd.png'), dpi=300)
plt.close()
print('5. Database ER Diagram created.')

print('All 5 high-resolution architectural diagrams generated successfully!')

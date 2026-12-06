# ResQ Project File Inventory & Technical Directory Audit

**Audit Date:** November 26, 2026  
**Auditor:** Senior Software Architect & Technical Lead  
**Scope:** Complete recursive repository inspection (`c:\Users\niran\OneDrive\Desktop\res-q-code`)  
**Repository Metrics:** 133 Files, 146,478 Total Lines of Code and Assets.

---

## 1. Directory Tree & Architecture Topology

```text
res-q-code/
├── audit_artifacts/                        # Technical audit reports, inventories & PDF generators
│   ├── figures/                            # High-resolution 300 DPI architectural vector diagrams
│   │   ├── diagram_ai_pipeline.png
│   │   ├── diagram_database_erd.png
│   │   ├── diagram_data_flow_state_machine.png
│   │   ├── diagram_nearest_neighbor_dispatch.png
│   │   └── diagram_system_architecture.png
│   ├── API_Endpoint_Inventory.md           # Complete catalog of all 28 FastAPI endpoints
│   ├── Database_Schema_Reference.md        # PostgreSQL 18 physical schema and PostGIS roadmap
│   ├── Environment_Variables_and_Configuration_Inventory.md # Redacted environment inventory
│   ├── Future_Development_Roadmap.md       # Roadmap for GPS tracking, radius expansion, rerouting
│   ├── Implementation_Status_Matrix.md     # Feature-by-feature evolution status matrix
│   ├── Project_File_Inventory.md           # Comprehensive repository file inventory
│   ├── Security_and_Risk_Assessment.md     # OWASP Top 10 analysis and RSK-01 to RSK-07 register
│   ├── build_complete_audit_pdf.py         # Master PDF compilation script (ReportLab)
│   ├── pdf_chapters_1_to_7.py              # Front Matter, Exec Summary, Files, Frontend, Backend, DB
│   ├── pdf_chapters_8_to_14.py             # AI Models, Freshness Engine, Config, Auth, Third-Party, State
│   ├── pdf_chapters_15_to_20.py            # Testing, Performance, Docker, Status Matrix, Risks, Roadmap
│   └── pdf_styles.py                       # Enterprise typography, color palette, page templates
├── food-rescue-frontend/                   # React 19 Frontend Web Application
│   ├── public/                             # Public static web assets
│   │   ├── favicon.svg                     # Browser favicon
│   │   └── icons.svg                       # SVG sprite definitions
│   ├── src/                                # Frontend source code tree
│   │   ├── assets/                         # Graphic assets and logos (hero.png, react.svg, vite.svg)
│   │   ├── components/                     # Component hierarchy
│   │   │   ├── common/                     # Reusable design system UI primitives
│   │   │   │   ├── Button.jsx              # Polymorphic button component with variants
│   │   │   │   ├── Card.jsx                # Container card with elevation and padding
│   │   │   │   ├── Input.jsx               # Labelled form input with validation styles
│   │   │   │   ├── Loader.jsx              # Animated spinner loader
│   │   │   │   └── Sidebar.jsx             # Adaptive multi-role collapsible navigation sidebar
│   │   │   ├── donor/                      # Donor-specific UI components
│   │   │   │   ├── DonationCard.jsx        # Summary card for posted donations
│   │   │   │   ├── DonationStatusBadge.jsx # Color-coded status chip for donation lifecycle
│   │   │   │   ├── DonorNavbar.jsx         # Header navbar with profile and mobile menu toggle
│   │   │   │   ├── FreshnessResultCard.jsx # AI category suggestion & freshness score breakdown
│   │   │   │   └── PostFoodForm.jsx        # Multi-field food donation submission form with AI trigger
│   │   │   ├── ngo/                        # NGO Coordinator UI components
│   │   │   │   ├── AcceptRejectButtons.jsx # Two-action CTA group for donation matching
│   │   │   │   ├── MatchedDonationCard.jsx # Card displaying urgent matched donations
│   │   │   │   ├── NGONavbar.jsx           # Header navbar for NGO coordinator session
│   │   │   │   └── UrgencyBadge.jsx        # Priority indicator (High, Medium, Low)
│   │   │   └── volunteer/                  # Volunteer Courier UI components
│   │   │       ├── AssignedPickupCard.jsx  # Active mission briefing card
│   │   │       ├── AvailabilityToggle.jsx  # Real-time online/offline dispatch toggle
│   │   │       ├── DeliveryStepper.jsx     # Visual 3-stage progress indicator
│   │   │       ├── MapView.jsx             # Cartographic SVG canvas / Leaflet container
│   │   │       ├── PickupRequestModal.jsx  # Pop-up modal for incoming automated dispatch
│   │   │       ├── RouteSummaryCard.jsx    # Metric breakdown of pickup & delivery legs
│   │   │       └── VolunteerNavbar.jsx     # Header navbar for volunteer courier session
│   │   ├── context/                        # React context state providers
│   │   │   ├── AuthContext.jsx             # JWT authentication and active user session state
│   │   │   └── ThemeContext.jsx            # Dark/light theme management
│   │   ├── hooks/                          # Custom React data hooks
│   │   │   ├── useDonations.js             # Hook managing donor donation state
│   │   │   ├── useMatchedDonations.js      # Hook managing NGO match queue
│   │   │   └── useVolunteerPickups.js      # Hook managing volunteer state machine & dispatch
│   │   ├── layouts/                        # Role layout shell containers
│   │   │   ├── DonorLayout.jsx             # Shell wrapper for donor routes
│   │   │   ├── NGOLayout.jsx               # Shell wrapper for NGO routes
│   │   │   └── VolunteerLayout.jsx         # Shell wrapper for volunteer routes
│   │   ├── pages/                          # Route page views
│   │   │   ├── auth/                       # Authentication views (Login, Register)
│   │   │   ├── donor/                      # Donor views (Dashboard, PostFood, MyDonations, Detail)
│   │   │   ├── ngo/                        # NGO views (Dashboard, MatchedDonations, History)
│   │   │   ├── volunteer/                  # Volunteer views (Dashboard, ActivePickup, History)
│   │   │   ├── admin/                      # Admin views (AdminDashboard, UserManagement, AuditTrail)
│   │   │   └── LandingPage.jsx             # Public home landing view
│   │   ├── services/                       # API communication clients (Axios)
│   │   │   ├── api.js                      # Axios base instance with JWT interceptors
│   │   │   ├── authService.js              # Auth API calls (login, register, me)
│   │   │   ├── donorService.js             # Donor API calls (create donation, get my donations)
│   │   │   ├── ngoService.js               # NGO API calls (matched donations, accept, reject)
│   │   │   ├── volunteerService.js         # Volunteer API calls (active mission, step forward)
│   │   │   └── aiService.js                # AI inference API calls (category prediction, freshness)
│   │   ├── App.jsx                         # Main application component with route tree
│   │   ├── index.css                       # Global Tailwind CSS directives
│   │   └── main.jsx                        # React root entry point
│   ├── package.json                        # Frontend dependencies manifest
│   ├── vite.config.js                      # Vite bundler configuration
│   └── tailwind.config.js                  # Tailwind design system tokens
├── server/                                 # FastAPI Backend Application
│   ├── app/                                # Backend core application package
│   │   ├── ai/                             # Artificial Intelligence & Machine Learning Subsystem
│   │   │   ├── models/                     # Model binary store (best_food_model_18class.keras)
│   │   │   ├── freshness_engine.py         # Kinetic freshness decay & urgency scoring engine
│   │   │   ├── model_loader.py             # Thread-safe MobileNetV2 singleton inference loader
│   │   │   └── model_metadata.json         # 18-class order, input shapes & preprocessing specs
│   │   ├── core/                           # System configuration and infrastructure
│   │   │   ├── config.py                   # Pydantic BaseSettings environment manager
│   │   │   ├── database.py                 # SQLAlchemy 2.0 engine, pool & get_db dependency
│   │   │   └── security.py                 # Bcrypt hashing, JWT token generation & verification
│   │   ├── models/                         # SQLAlchemy 2.0 ORM Database Models
│   │   │   ├── audit_log.py                # AuditLog model definition
│   │   │   ├── donation.py                 # Donation model definition (19 attributes)
│   │   │   └── user.py                     # User model definition (Bcrypt hash & roles)
│   │   ├── routers/                        # REST API Route Controllers (28 Endpoints)
│   │   │   ├── admin.py                    # Admin management routes
│   │   │   ├── ai.py                       # AI inference routes (category & freshness)
│   │   │   ├── auth.py                     # Authentication routes (login, register, me)
│   │   │   ├── donations.py                # Donor donation lifecycle routes & cancel
│   │   │   ├── health.py                   # System health & readiness probes
│   │   │   ├── ngo.py                      # NGO matching, accept & reject routes
│   │   │   └── volunteer.py                # Volunteer mission, availability & step routes
│   │   ├── schemas/                        # Pydantic v2 Request & Response Schemas
│   │   │   ├── donation.py                 # DonationCreate, DonationResponse schemas
│   │   │   ├── user.py                     # UserCreate, UserLogin, UserResponse schemas
│   │   │   └── ai.py                       # FreshnessRequest, PredictionResponse schemas
│   │   └── main.py                         # FastAPI application factory, CORS & router mounting
│   ├── requirements.txt                    # Python backend dependencies manifest
│   └── alembic.ini                         # Database migration configuration
├── Complete_Project_Technical_Audit_and_Documentation.pdf # Master Audit PDF Deliverable (25 Pages)
└── README.md                               # Project README
```

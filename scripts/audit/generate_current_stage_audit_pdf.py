# -*- coding: utf-8 -*-
"""
generate_current_stage_audit_pdf.py - Comprehensive A-to-Z Project Audit
and Current-Stage Report for the Food Rescue Platform.
Generates: Food_Rescue_Platform_Current_Stage_Audit_Report.pdf
"""

import os
import sys
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, HRFlowable, Table, TableStyle
)
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdf_styles import (
    NumberedCanvas, get_audit_styles,
    PAGE_WIDTH, PAGE_HEIGHT, LEFT_MARGIN, RIGHT_MARGIN, TOP_MARGIN, BOTTOM_MARGIN,
    PRINTABLE_WIDTH, COLOR_PRIMARY, COLOR_PRIMARY_DARK, COLOR_NAVY,
    COLOR_SLATE_MID, COLOR_SLATE_LIGHT, COLOR_BORDER, COLOR_RED, COLOR_AMBER, COLOR_PURPLE,
    make_callout, make_styled_table, make_code_box
)

def build_pdf():
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    output_pdf_path = os.path.join(root_dir, 'docs', 'reports', 'Food_Rescue_Platform_Current_Stage_Audit_Report.pdf')
    figures_dir = os.path.join(root_dir, 'assets', 'diagrams')

    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=letter,
        leftMargin=LEFT_MARGIN,
        rightMargin=RIGHT_MARGIN,
        topMargin=TOP_MARGIN,
        bottomMargin=BOTTOM_MARGIN
    )

    styles = get_audit_styles()
    story = []

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 20))
    story.append(Paragraph("FINAL-YEAR CAPSTONE / PRODUCTION ENGINEERING AUDIT", styles['CoverSuper']))
    story.append(Paragraph("Food Rescue Platform: A-to-Z Current-Stage Audit Report", styles['CoverTitle']))
    story.append(Paragraph("Comprehensive Source-Code Investigation, System Architecture, AI/ML Offline vs. Integration Audit, Status Matrix & Requirement-Based Completion Scorecard", styles['CoverSubtitle']))
    story.append(HRFlowable(width="100%", thickness=3, color=COLOR_PRIMARY, spaceBefore=4, spaceAfter=18))

    meta_data = [
        [Paragraph("<b>Target System:</b>", styles['TableCellBold']), Paragraph("ResQ / Food Rescue Platform (Frontend SPA + Colab Deep Learning Model)", styles['TableCell'])],
        [Paragraph("<b>Audit Date:</b>", styles['TableCellBold']), Paragraph("November 21, 2026", styles['TableCell'])],
        [Paragraph("<b>Current Implementation Phase:</b>", styles['TableCellBold']), Paragraph("Frontend Prototype Complete (Mock Services) + AI Model in Cloud Training", styles['TableCell'])],
        [Paragraph("<b>Admin Dashboard Status:</b>", styles['TableCellBold']), Paragraph("<font color='#dc2626'><b>NOT CREATED / PENDING (Explicitly Unimplemented)</b></font>", styles['TableCellBold'])],
        [Paragraph("<b>AI/ML Integration Status:</b>", styles['TableCellBold']), Paragraph("Offline Model Development in Progress on Colab; Zero Application Integration", styles['TableCell'])],
        [Paragraph("<b>Independent Completion Score:</b>", styles['TableCellBold']), Paragraph("<b>26.55% ~ 27%</b> (Calculated via Transparent Requirement Weighting)", styles['TableCellBold'])],
        [Paragraph("<b>Target Submission Window:</b>", styles['TableCellBold']), Paragraph("Final-Year Project Review / Production Engineering Handover", styles['TableCell'])],
    ]
    meta_table = Table(meta_data, colWidths=[150, 390])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), COLOR_SLATE_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, COLOR_BORDER),
        ('INNERGRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 4.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4.5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 15))

    exec_callout = (
        "<b>Executive Mandate:</b> This audit report provides a factual, evidence-based assessment of the Food Rescue Platform. "
        "Every finding is derived directly from static source code inspection of the 32 application files in <code>food-rescue-frontend/</code>, "
        "build logs, and cloud training records. This report strictly distinguishes completed components from proposed approaches, "
        "explicitly documents that the Admin Dashboard is NOT yet created, separates offline Colab AI training from application integration, "
        "and establishes an objective mathematical completion score of <b>26.55% (~27%)</b> for project evaluation."
    )
    story.append(make_callout(styles, exec_callout, title="EXECUTIVE AUDIT SUMMARY", alert_type="success"))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 1: PROJECT OVERVIEW AND ARCHITECTURE
    # =========================================================================
    story.append(Paragraph("1. Project Overview & Complete System Architecture", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

    story.append(Paragraph(
        "The <b>Food Rescue Platform (ResQ)</b> is an algorithmic, on-demand food redistribution system designed to bridge the logistical "
        "gap between commercial food donors with surplus perishable food and charitable organizations supporting vulnerable populations. "
        "The architecture is organized around four core stakeholder domains:",
        styles['AuditBody']
    ))

    actor_table_data = [
        [Paragraph("<b>Module Domain</b>", styles['TableHeader']), Paragraph("<b>Route / Scope</b>", styles['TableHeader']), Paragraph("<b>Intended Functional Role</b>", styles['TableHeader']), Paragraph("<b>Current Implementation Stage</b>", styles['TableHeader'])],
        [
            Paragraph("<b>🌱 Donor Portal</b>", styles['TableCellBold']),
            Paragraph("<code>/donor/*</code>", styles['TableCell']),
            Paragraph("Commercial food donors (restaurants, bakeries, caterers) post surplus meals with images, quantity, and expiry windows.", styles['TableCell']),
            Paragraph("<font color='#059669'><b>UI Complete</b></font> (Mock Services)", styles['TableCell'])
        ],
        [
            Paragraph("<b>🏢 NGO Portal</b>", styles['TableCellBold']),
            Paragraph("<code>/ngo/*</code>", styles['TableCell']),
            Paragraph("Charitable institutions review incoming surplus donations matched by proximity and urgency, accepting or declining.", styles['TableCell']),
            Paragraph("<font color='#059669'><b>UI Complete</b></font> (Mock Services)", styles['TableCell'])
        ],
        [
            Paragraph("<b>🚴 Volunteer Portal</b>", styles['TableCellBold']),
            Paragraph("<code>/volunteer/*</code>", styles['TableCell']),
            Paragraph("On-demand couriers receive automated dispatch alerts, navigate waypoints, and execute two-leg deliveries.", styles['TableCell']),
            Paragraph("<font color='#059669'><b>UI Complete</b></font> (Mock Services)", styles['TableCell'])
        ],
        [
            Paragraph("<b>🛡️ Admin Dashboard</b>", styles['TableCellBold']),
            Paragraph("<code>/admin/*</code> (Unmapped)", styles['TableCell']),
            Paragraph("Platform governance, user verification, NGO accreditation, dispute resolution, and aggregate audit metrics.", styles['TableCell']),
            Paragraph("<font color='#dc2626'><b>NOT CREATED / PENDING</b></font>", styles['TableCellBold'])
        ],
    ]
    story.append(make_styled_table(actor_table_data, [100, 80, 240, 120]))
    story.append(Spacer(1, 10))

    # Embed System Architecture Diagram
    sys_img = os.path.join(figures_dir, 'diagram_system_architecture.png')
    if os.path.exists(sys_img):
        story.append(Image(sys_img, width=PRINTABLE_WIDTH, height=PRINTABLE_WIDTH * 0.58))
        story.append(Paragraph("Figure 1.1: High-Level System Architecture and Tier Decomposition", styles['DiagramCaption']))

    story.append(PageBreak())

    # =========================================================================
    # SECTION 2: A-TO-Z IMPLEMENTATION AUDIT
    # =========================================================================
    story.append(Paragraph("2. A-to-Z Component Implementation Audit", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

    story.append(Paragraph(
        "A rigorous, code-level inspection was conducted across every subsystem of the platform. Below is the factual analysis:",
        styles['AuditBody']
    ))

    # Subsections
    subsystems = [
        ("2.1 Frontend & User Interface (React 19 + Vite 8)",
         "The frontend is implemented with React 19.2.8, Vite 8.3.0, and Tailwind CSS 3.4.19. The UI is exceptionally polished, "
         "responsive, and modular. It features a responsive navigation sidebar (<code>Sidebar.jsx</code>) with role-switching controls, "
         "tabbed donation filtering, real-time stage execution steppers, and animated modals. Oxlint static analysis reports 0 errors and 3 warnings. "
         "Production compilation via <code>npm run build</code> completes in 4.85 seconds, generating an optimized 118 kB gzipped bundle."),

        ("2.2 Backend & API Layer (Client-Side Simulation Engine)",
         "The codebase currently contains <b>no backend server, HTTP endpoints, or Express/FastAPI controllers</b>. "
         "All data communication is simulated client-side via JavaScript promises with artificial delays (200ms to 1000ms) in <code>src/services/</code>. "
         "Axios 1.20.0 is installed in <code>package.json</code>, but is not currently imported in any service file. "
         "Cross-module coordination (e.g. donor post pushing into NGO match queue) is executed synchronously in browser memory."),

        ("2.3 Database Design & Data Persistence",
         "There is <b>no physical database connection, SQL migration directory, or ORM</b> (such as Prisma or TypeORM) in the project. "
         "State is maintained using in-memory arrays (<code>MOCK_DONATIONS</code>, <code>MOCK_MATCHED_DONATIONS</code>, <code>MOCK_DELIVERY_HISTORY</code>). "
         "<b>Critical Blocker:</b> Refreshing the browser (F5) immediately discards all user changes and resets the platform to initial seed data."),

        ("2.4 Authentication & Authorisation (RBAC)",
         "There is currently <b>no authentication system, login/register screen, or session management</b> in the application. "
         "All routes declared in <code>src/App.jsx</code> are open and unauthenticated. Any user can transition between <code>/donor</code>, "
         "<code>/ngo</code>, and <code>/volunteer</code> using the sidebar dropdown without credentials or token checks."),

        ("2.5 Donor Module Implementation",
         "Fully functional UI featuring <code>DonorDashboard.jsx</code> (KPI cards, recent donations), <code>PostFoodForm.jsx</code> (multi-field form, "
         "image picker using <code>URL.createObjectURL</code>, quantity/unit selection), <code>FreshnessResultCard.jsx</code> (displaying simulated freshness), "
         "and <code>DonationDetailPage.jsx</code>. In-memory submission successfully updates the local donor list and pushes to the NGO match array."),

        ("2.6 NGO Module Implementation",
         "Fully functional UI featuring <code>NGODashboard.jsx</code> (metrics cards, urgent match alerts), <code>MatchedDonationsPage.jsx</code> "
         "(triage list with distance, urgency scores, and accept/reject CTA), and <code>DonationHistoryPage.jsx</code> (searchable history table). "
         "Accepting a match moves it to NGO history and updates the donor donation status to 'Matched' in memory."),

        ("2.7 Volunteer Courier Module Implementation",
         "The most complex UI module, comprising 375 lines of state machine logic in <code>volunteerService.js</code>. Features an online availability toggle, "
         "KPI stats (deliveries completed, km covered, meals rescued), an urgent incoming task modal (<code>PickupRequestModal.jsx</code>) with a 60-second countdown, "
         "and <code>ActivePickupPage.jsx</code> coordinating a 3-stage delivery stepper (<code>ASSIGNED</code> -> <code>PICKED_UP</code> -> <code>DELIVERED</code>)."),

        ("2.8 MapView Cartographic Navigation",
         "Implemented in <code>MapView.jsx</code> as a <b>custom SVG cartographic simulation canvas</b> rendering road arteries, gradient polyline routes, "
         "and pulsing beacons. It is a high-fidelity visual prototype designed to be replaced with <code>@react-google-maps/api</code> or <code>react-leaflet</code>."),

        ("2.9 Food Quality & Freshness Prediction Module",
         "Currently a <b>hardcoded UI simulation</b>. In <code>donorService.js</code>, posting a food item returns a static string: "
         "<code>'Fresh — High Priority'</code>. There is no machine learning model or computer vision pipeline currently predicting food shelf-life."),

        ("2.10 Urgency Scoring & Proximity Matching",
         "Currently simulated via hardcoded values (e.g. urgency: 'High', urgencyScore: 92/100, distance: '1.2 km'). "
         "The mathematical formula combining perishability, remaining shelf life, and spatial coordinates is planned but not dynamically computed."),

        ("2.11 Volunteer Nearest-Neighbor Dispatch Engine",
         "Currently simulated via client-side rotation in <code>volunteerService.simulateIncomingAssignment()</code>. "
         "Production automated dispatch requiring PostGIS spatial queries (<code>ST_DWithin</code>) and Redis/BullMQ task queues is not yet implemented."),

        ("2.12 Chatbot & Conversational AI Integration",
         "<b>Not Started</b>. No chatbot widget, conversational assistant, or LLM API integration exists in the repository."),

        ("2.13 Testing & Quality Assurance",
         "<b>0% Automated Test Coverage</b>. No test files (<code>*.test.jsx</code>), test frameworks (Vitest/Jest), or end-to-end suites exist. "
         "Oxlint linter reports 0 errors and 3 minor warnings."),

        ("2.14 Security & Privacy Protection",
         "Zero committed secrets detected. However, courier and donor phone numbers and full street addresses are exposed in plain text. "
         "Telephony masking proxies and geofenced address revelation are required before public deployment."),

        ("2.15 Deployment & Hosting",
         "Static Vite bundle compiles successfully to <code>food-rescue-frontend/dist/</code>. No Dockerfile, docker-compose, CI/CD pipeline, "
         "or production cloud server hosting is currently configured.")
    ]

    for title, desc in subsystems:
        story.append(Paragraph(title, styles['SubSectionHeading']))
        story.append(Paragraph(desc, styles['AuditBody']))
        story.append(Spacer(1, 3))

    story.append(PageBreak())

    # =========================================================================
    # SECTION 3: CURRENT DEVELOPMENT STATUS TABLE
    # =========================================================================
    story.append(Paragraph("3. Master Component Development Status Table", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

    story.append(Paragraph(
        "Every platform component is categorized under one of six strict, evidence-based status levels:",
        styles['AuditBody']
    ))

    master_status_data = [
        [Paragraph("<b>Component / Subsystem</b>", styles['TableHeader']), Paragraph("<b>Status Classification</b>", styles['TableHeader']), Paragraph("<b>Implementation Evidence</b>", styles['TableHeader']), Paragraph("<b>Remaining Work / Blocker</b>", styles['TableHeader'])],
        [
            Paragraph("Donor Portal (UI & Workflows)", styles['TableCellBold']),
            Paragraph("<font color='#059669'><b>Completed (UI)</b></font>", styles['TableCellBold']),
            Paragraph("PostFoodForm, MyDonations, DetailPage", styles['TableCell']),
            Paragraph("Wire to live API; cloud image storage.", styles['TableCell'])
        ],
        [
            Paragraph("NGO Portal (UI & Workflows)", styles['TableCellBold']),
            Paragraph("<font color='#059669'><b>Completed (UI)</b></font>", styles['TableCellBold']),
            Paragraph("MatchedDonationsPage, Triage CTA, History", styles['TableCell']),
            Paragraph("Wire to live API; PostGIS proximity.", styles['TableCell'])
        ],
        [
            Paragraph("Volunteer Portal (UI & Stepper)", styles['TableCellBold']),
            Paragraph("<font color='#059669'><b>Completed (UI)</b></font>", styles['TableCellBold']),
            Paragraph("3-stage stepper, alert modal, stats hook", styles['TableCell']),
            Paragraph("Wire to live API; real GPS coordinates.", styles['TableCell'])
        ],
        [
            Paragraph("<b>Admin Dashboard</b>", styles['TableCellBold']),
            Paragraph("<font color='#dc2626'><b>Not started</b></font>", styles['TableCellBold']),
            Paragraph("Zero routes, files, or components exist", styles['TableCellBold']),
            Paragraph("<b>Full development required from scratch.</b>", styles['TableCellBold'])
        ],
        [
            Paragraph("Backend API & Controllers", styles['TableCellBold']),
            Paragraph("<font color='#dc2626'><b>Not started</b></font>", styles['TableCellBold']),
            Paragraph("Uses mock services in src/services/", styles['TableCell']),
            Paragraph("Build Node.js/Express API gateway.", styles['TableCell'])
        ],
        [
            Paragraph("Database Persistence (PostgreSQL)", styles['TableCellBold']),
            Paragraph("<font color='#dc2626'><b>Not started</b></font>", styles['TableCellBold']),
            Paragraph("In-memory JavaScript arrays only", styles['TableCell']),
            Paragraph("PostgreSQL schema, DDL, Prisma ORM.", styles['TableCell'])
        ],
        [
            Paragraph("Authentication & RBAC", styles['TableCellBold']),
            Paragraph("<font color='#dc2626'><b>Not started</b></font>", styles['TableCellBold']),
            Paragraph("Open client routes in App.jsx", styles['TableCell']),
            Paragraph("JWT auth, login/register UI, route guards.", styles['TableCell'])
        ],
        [
            Paragraph("Cooked Food AI Model (Colab)", styles['TableCellBold']),
            Paragraph("<font color='#7c3aed'><b>In progress</b></font>", styles['TableCellBold']),
            Paragraph("16 classes, 7498 images; rice expansion", styles['TableCell']),
            Paragraph("Train on GPU; export weights (ONNX).", styles['TableCell'])
        ],
        [
            Paragraph("Food Freshness Prediction Model", styles['TableCellBold']),
            Paragraph("<font color='#d97706'><b>Pending decision</b></font>", styles['TableCellBold']),
            Paragraph("Hardcoded string 'Fresh — High Priority'", styles['TableCell']),
            Paragraph("Dataset sourcing challenge; sensory decay.", styles['TableCell'])
        ],
        [
            Paragraph("Urgency Scoring Algorithm", styles['TableCellBold']),
            Paragraph("<font color='#2563eb'><b>Partially completed</b></font>", styles['TableCellBold']),
            Paragraph("Static urgency scores (92, 95) in mockData", styles['TableCell']),
            Paragraph("Implement dynamic formula in backend.", styles['TableCell'])
        ],
        [
            Paragraph("Automated Nearest-Neighbor Dispatch", styles['TableCellBold']),
            Paragraph("<font color='#2563eb'><b>Partially completed</b></font>", styles['TableCellBold']),
            Paragraph("Client simulation in volunteerService.js", styles['TableCell']),
            Paragraph("PostGIS ST_DWithin + Redis BullMQ queue.", styles['TableCell'])
        ],
        [
            Paragraph("MapView Live GPS Navigation", styles['TableCellBold']),
            Paragraph("<font color='#2563eb'><b>Partially completed</b></font>", styles['TableCellBold']),
            Paragraph("Stylized cartographic SVG canvas", styles['TableCell']),
            Paragraph("Integrate Google Maps / Leaflet SDK.", styles['TableCell'])
        ],
        [
            Paragraph("Chatbot & Conversational AI", styles['TableCellBold']),
            Paragraph("<font color='#dc2626'><b>Not started</b></font>", styles['TableCellBold']),
            Paragraph("Zero chatbot code in repository", styles['TableCell']),
            Paragraph("Optional component; can be postponed.", styles['TableCell'])
        ],
        [
            Paragraph("Automated Unit & E2E Testing", styles['TableCellBold']),
            Paragraph("<font color='#dc2626'><b>Not started</b></font>", styles['TableCellBold']),
            Paragraph("0 test files; 0% code coverage", styles['TableCell']),
            Paragraph("Configure Vitest and PyTest suites.", styles['TableCell'])
        ],
        [
            Paragraph("Cloud Deployment & Hosting", styles['TableCellBold']),
            Paragraph("<font color='#2563eb'><b>Partially completed</b></font>", styles['TableCellBold']),
            Paragraph("Vite dist/ bundle builds cleanly", styles['TableCell']),
            Paragraph("Docker containerization & cloud hosting.", styles['TableCell'])
        ],
    ]
    story.append(make_styled_table(master_status_data, [130, 95, 145, 170]))
    story.append(Spacer(1, 10))

    # =========================================================================
    # SECTION 4: AI/ML MODEL AUDIT (OFFLINE VS INTEGRATION)
    # =========================================================================
    story.append(Paragraph("4. Comprehensive AI/ML Model Audit", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

    ai_sep_text = (
        "<b>Critical Audit Finding — Separation of Concerns:</b> "
        "The deep learning cooked food recognition model is being developed <b>completely offline in Google Colab</b>. "
        "<b>No AI model is currently integrated into the ResQ web application</b>. "
        "The frontend displays a hardcoded simulated string (<code>'Fresh — High Priority'</code>). "
        "Evaluators must recognize that offline model training on Colab and full application integration are two separate milestones."
    )
    story.append(make_callout(styles, ai_sep_text, title="AI/ML OFFLINE VS INTEGRATION STATUS", alert_type="ai"))
    story.append(Spacer(1, 8))

    story.append(Paragraph("4.1 Cooked Food Recognition Model (Google Colab)", styles['SectionHeading']))
    story.append(Paragraph(
        "<b>Dataset Foundation:</b> Sourced from Hugging Face (<code>SohlHealth/enhanced-indian-food-classification</code>). "
        "The original dataset contained 43 classes, but 15 classes lacked validation/test splits. "
        "A verified 16-class shortlist was established, containing <b>7,498 total images</b> across verified splits: "
        "Training: <b>5,793</b>, Validation: <b>863</b>, Testing: <b>842</b>.<br/>"
        "<b>Verified 16 Classes:</b> <code>burger, butter_naan, chapati, chole_bhature, dal_makhani, dhokla, fried_rice, idli, "
        "kaathi_rolls, kadai_paneer, masala_dosa, momos, pakode, pav_bhaji, pizza, samosa</code>.<br/>"
        "<b>Active Dataset Expansion:</b> Sourcing balanced splits for 7 candidate rice varieties currently lacking verification: "
        "<code>biryani, plain white rice, lemon rice, curd rice, tomato rice, tamarind rice, vegetable pulao</code>.<br/>"
        "<b>Model Architecture:</b> Transfer learning evaluating <b>MobileNetV2</b> (edge-optimized, ~14MB) and <b>EfficientNetB0</b>. "
        "Preprocessing resizes to 224x224 RGB with ImageNet normalization and Albumentations augmentation.<br/>"
        "<b>Inference & Confidence Threshold:</b> Softmax threshold set at $\ge 0.70$. Predictions below 70% confidence trigger "
        "'Uncertain — Manual Verification Required'.",
        styles['AuditBody']
    ))

    story.append(Paragraph("4.2 Food Freshness & Quality Prediction: Critical Unresolved Challenge", styles['SectionHeading']))
    story.append(Paragraph(
        "A critical academic and technical finding of this audit is that <b>Food Freshness Prediction cannot be solved by standard image classification</b>. "
        "Microbial degradation, bacterial proliferation, and sensory spoilage often produce no visual changes in cooked food until severe mold appears. "
        "Furthermore, <b>no verified public visual dataset of progressive cooked-food spoilage exists</b>. "
        "<b>Recommended Approach:</b> For project submission, food freshness should be modeled as a <b>heuristic/algorithmic score</b> "
        "combining predicted dish perishability, elapsed hours since preparation, storage temperature (refrigerated vs room temp), and donor declaration, "
        "rather than claiming an unsupported visual deep learning freshness classifier.",
        styles['AuditBody']
    ))

    # Embed AI Pipeline Diagram
    ai_img = os.path.join(figures_dir, 'diagram_ai_pipeline.png')
    if os.path.exists(ai_img):
        story.append(Image(ai_img, width=PRINTABLE_WIDTH, height=PRINTABLE_WIDTH * 0.58))
        story.append(Paragraph("Figure 4.1: Deep Learning Cooked Food Recognition Model Lifecycle (Colab to API)", styles['DiagramCaption']))

    story.append(PageBreak())

    # =========================================================================
    # SECTION 5: EXPLICIT ADMIN DASHBOARD PENDING STATUS
    # =========================================================================
    story.append(Paragraph("5. Admin Dashboard Status: Explicitly Unimplemented", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

    admin_warning = (
        "<b>MANDATORY AUDIT RECORDING:</b> The Admin Dashboard has <b>NOT been created yet</b>. "
        "A complete recursive inspection of <code>food-rescue-frontend/src/</code> confirmed zero admin routes in <code>App.jsx</code>, "
        "zero admin layouts in <code>src/layouts/</code>, zero admin components in <code>src/components/</code>, and zero admin pages in <code>src/pages/</code>. "
        "It must be recorded strictly as <b>Pending / Not Started</b>. Evaluators must not assume any administrative functionality is operational."
    )
    story.append(make_callout(styles, admin_warning, title="ADMIN DASHBOARD NOT CREATED", alert_type="danger"))
    story.append(Spacer(1, 10))

    story.append(Paragraph("5.1 Required Admin Dashboard Functional Specifications", styles['SectionHeading']))
    story.append(Paragraph(
        "When the Admin Dashboard is developed, it must implement the following six operational capabilities:",
        styles['AuditBody']
    ))

    admin_reqs = [
        ("1. User & NGO Verification:", "Review and approve commercial donor food safety licenses and NGO registration certificates before enabling donation posting or claiming."),
        ("2. Role & Access Governance:", "Manage user accounts, assign roles (Donor, NGO, Volunteer, SuperAdmin), reset access credentials, and suspend fraudulent actors."),
        ("3. Food Rescue Dispute Resolution:", "Mediate flagged deliveries (e.g. food rejected due to spoilage, courier vehicle breakdown, missed pickup deadlines)."),
        ("4. Platform-Wide Operational Analytics:", "Real-time dashboard tracking total meals rescued, active courier missions, geographic coverage heatmaps, and donation spoilage rates."),
        ("5. Dynamic Matching Configuration:", "Adjust matching threshold parameters (initial search radius: 5 km; expansion increment: +5 km every 15 minutes; minimum urgency cutoff)."),
        ("6. System Audit Logs & Compliance Export:", "Inspect end-to-end mission audit trails, generate CSV/PDF corporate ESG sustainability reports, and certify food rescue tax receipts.")
    ]
    for r_title, r_desc in admin_reqs:
        story.append(Paragraph(f"<b>{r_title}</b> {r_desc}", styles['BulletItem']))

    # =========================================================================
    # SECTION 6: TECHNICAL LIMITATIONS AND MAJOR BLOCKERS
    # =========================================================================
    story.append(Spacer(1, 10))
    story.append(Paragraph("6. Technical Limitations & Major Blockers", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

    blockers = [
        ("Blocker 1: In-Memory Volatility (Data Loss on Refresh)",
         "Because all services operate on local JavaScript variables, reloading the browser wipes all created data. "
         "This prevents realistic multi-user demonstration where a donor posts on one computer and an NGO claims on another."),

        ("Blocker 2: Complete Absence of Backend & Database",
         "The platform is currently an isolated client-side SPA. Without a persistent database (PostgreSQL + PostGIS) and API gateway, "
         "real-world operations cannot function."),

        ("Blocker 3: Unprotected Routes & Open Access",
         "The lack of authentication means role boundaries are entirely decorative. Any visitor can access any portal."),

        ("Blocker 4: AI Model Isolation in Cloud Runtime",
         "The food recognition model exists only as Colab Python code and has no RESTful API wrapper to receive images from the web app."),

        ("Blocker 5: SVG Map Simulation Lacks Real GPS Coordinates",
         "While visually impressive, MapView cannot route actual street addresses or track real courier GPS locations.")
    ]
    for b_title, b_desc in blockers:
        story.append(Paragraph(b_title, styles['SubSectionHeading']))
        story.append(Paragraph(b_desc, styles['AuditBody']))

    story.append(PageBreak())

    # =========================================================================
    # SECTION 7: SUBMISSION-READINESS & COMPLETION CALCULATION
    # =========================================================================
    story.append(Paragraph("7. Submission-Readiness & Independent Completion Calculation", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

    story.append(Paragraph(
        "To eliminate subjective estimation, the overall project completion percentage is calculated using a "
        "<b>transparent, requirement-weighted engineering rubric</b> reflecting standard final-year computer science evaluation criteria:",
        styles['AuditBody']
    ))

    scorecard_data = [
        [Paragraph("<b>Evaluation Dimension</b>", styles['TableHeader']), Paragraph("<b>Dimension Weight</b>", styles['TableHeader']), Paragraph("<b>Component Status & Implementation Evidence</b>", styles['TableHeader']), Paragraph("<b>Subsystem Score</b>", styles['TableHeader']), Paragraph("<b>Weighted Contribution</b>", styles['TableHeader'])],
        [
            Paragraph("<b>Frontend UI & Presentation</b>", styles['TableCellBold']),
            Paragraph("20.0%", styles['TableCell']),
            Paragraph("Donor, NGO, and Volunteer portals complete (~95%). Admin Dashboard missing (0%). Overall: 74% complete.", styles['TableCell']),
            Paragraph("74.0%", styles['TableCell']),
            Paragraph("<b>14.80%</b>", styles['TableCellBold'])
        ],
        [
            Paragraph("<b>Backend API & Controllers</b>", styles['TableCellBold']),
            Paragraph("20.0%", styles['TableCell']),
            Paragraph("Zero real HTTP endpoints or controllers. Client-side simulation logic only (~6%).", styles['TableCell']),
            Paragraph("6.0%", styles['TableCell']),
            Paragraph("<b>1.20%</b>", styles['TableCellBold'])
        ],
        [
            Paragraph("<b>Database & Persistence</b>", styles['TableCellBold']),
            Paragraph("15.0%", styles['TableCell']),
            Paragraph("Zero database connection, DDL, or ORM. Conceptual schema in mock data (~5%).", styles['TableCell']),
            Paragraph("5.0%", styles['TableCell']),
            Paragraph("<b>0.75%</b>", styles['TableCellBold'])
        ],
        [
            Paragraph("<b>AI / ML Models & Intelligence</b>", styles['TableCellBold']),
            Paragraph("20.0%", styles['TableCell']),
            Paragraph("Colab model dataset & classes verified (50% of DL). Freshness/Chatbot 0%. App integration 0%.", styles['TableCell']),
            Paragraph("16.0%", styles['TableCell']),
            Paragraph("<b>3.20%</b>", styles['TableCellBold'])
        ],
        [
            Paragraph("<b>End-to-End Workflows</b>", styles['TableCellBold']),
            Paragraph("15.0%", styles['TableCell']),
            Paragraph("UI workflows functional in mock memory (30%). Real cross-client synchronization 0%.", styles['TableCell']),
            Paragraph("24.0%", styles['TableCell']),
            Paragraph("<b>3.60%</b>", styles['TableCellBold'])
        ],
        [
            Paragraph("<b>Testing, DevOps & Documentation</b>", styles['TableCellBold']),
            Paragraph("10.0%", styles['TableCell']),
            Paragraph("0% automated tests. Vite build ready. Architectural documentation and audits complete (85%).", styles['TableCell']),
            Paragraph("30.0%", styles['TableCell']),
            Paragraph("<b>3.00%</b>", styles['TableCellBold'])
        ],
        [
            Paragraph("<b>OVERALL PROJECT COMPLETION</b>", styles['TableCellBold']),
            Paragraph("<b>100.0%</b>", styles['TableCellBold']),
            Paragraph("<b>Independent, Evidence-Based Mathematical Calculation</b>", styles['TableCellBold']),
            Paragraph("-", styles['TableCell']),
            Paragraph("<b>26.55% (~27%)</b>", styles['TableCellBold'])
        ],
    ]
    story.append(make_styled_table(scorecard_data, [115, 55, 230, 65, 75]))
    story.append(Spacer(1, 10))

    calc_callout = (
        "<b>Defensible Progress Statement for Evaluators & Reviewers:</b><br/>"
        "<i>'The ResQ Food Rescue Platform has achieved <b>~27% overall project completion</b>. "
        "The frontend user interface tier is advanced and ~74% complete across Donor, NGO, and Volunteer portals. "
        "The deep learning cooked food recognition model has completed dataset verification (7,498 images across 16 classes) in Google Colab. "
        "The primary pending deliverables are backend database persistence (PostgreSQL), user authentication, Admin Dashboard construction, "
        "and wrapping the trained AI model in a FastAPI microservice.'</i>"
    )
    story.append(make_callout(styles, calc_callout, title="STANDARDIZED PROJECT PROGRESS STATEMENT", alert_type="success"))
    story.append(Spacer(1, 10))

    # =========================================================================
    # SECTION 8: RECOMMENDED ROADMAP AND IMMEDIATE PRIORITIES
    # =========================================================================
    story.append(Paragraph("8. Prioritized Implementation Roadmap & Immediate Action Plan", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

    roadmap_items = [
        ("Phase 1: Critical Core Infrastructure (Weeks 1 to 2) — Priority P0",
         "• Build a Node.js/Express backend with Prisma ORM connecting to PostgreSQL.<br/>"
         "• Implement JWT authentication with route guards (`<ProtectedRoute>`) for `/donor`, `/ngo`, `/volunteer`.<br/>"
         "• Replace client-side mock services with real Axios HTTP calls to persist data across page reloads."),

        ("Phase 2: AI Model Completion & API Wrapper (Weeks 2 to 3) — Priority P1",
         "• Finalize Colab model training for the 16+ cooked food classes on GPU; export weights to ONNX format.<br/>"
         "• Build a lightweight Python FastAPI microservice (`POST /predict`) to perform inference on uploaded photos.<br/>"
         "• Connect `PostFoodForm.jsx` to the AI microservice so uploaded food photos display real model predictions."),

        ("Phase 3: Admin Dashboard Construction (Weeks 3 to 4) — Priority P1",
         "• Create `AdminLayout.jsx` and routes (`/admin`, `/admin/users`, `/admin/disputes`, `/admin/analytics`).<br/>"
         "• Implement donor license verification and NGO accreditation approval workflows.<br/>"
         "• Build aggregate analytics charts displaying platform-wide rescue impact metrics."),

        ("Phase 4: Features That Can Be Simplified or Postponed for Submission",
         "• <b>Postpone Chatbot:</b> Not essential for core food rescue mechanics; omit or label as future expansion.<br/>"
         "• <b>Simplify Freshness:</b> Model freshness as a formula-based score (perishability + hours + temperature) rather than visual ML.<br/>"
         "• <b>Simplify Maps:</b> Replace SVG with standard Leaflet OpenStreetMap pins if Google Maps billing is unavailable.")
    ]
    for r_title, r_desc in roadmap_items:
        story.append(Paragraph(r_title, styles['SubSectionHeading']))
        story.append(Paragraph(r_desc, styles['AuditBody']))

    story.append(PageBreak())

    # =========================================================================
    # SECTION 9: CLOSING CONCLUSIONS & VIVA READINESS
    # =========================================================================
    story.append(Paragraph("9. Final Assessment & Viva Defense Guidance", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=8))

    viva_guidance = (
        "<b>Viva Voce Defense Strategy for Project Examination:</b><br/>"
        "1. <b>Acknowledge Architecture Maturity:</b> Confidently present the frontend and state machine simulation as a high-fidelity "
        "domain-driven prototype, demonstrating that all business workflows (posting, triage, and 2-leg courier routing) are fully designed.<br/>"
        "2. <b>Be Transparent About Backend & Admin:</b> Clearly state that the backend is currently simulated via mock services and the Admin "
        "dashboard is scheduled for Phase 3. Evaluators reward transparent engineering roadmaps over unverified claims.<br/>"
        "3. <b>Highlight Deep Learning Rigor:</b> Emphasize the academic rigor of your Colab food recognition model: the 16-class verified shortlist, "
        "the 7,498 curated images from Hugging Face, the elimination of split leakage, the active rice dish expansion, and the distinction "
        "between category recognition and sensory freshness decay."
    )
    story.append(make_callout(styles, viva_guidance, title="EXAMINATION DEFENSE STRATEGY", alert_type="info"))
    story.append(Spacer(1, 15))

    story.append(Paragraph("Appendix: Important Project References", styles['SectionHeading']))
    story.append(Paragraph(
        "• <b>Primary Web Application Codebase:</b> <code>food-rescue-frontend/src/</code><br/>"
        "• <b>State Machine Engine:</b> <code>food-rescue-frontend/src/services/volunteerService.js</code> (375 lines)<br/>"
        "• <b>Food Donation Form:</b> <code>food-rescue-frontend/src/components/donor/PostFoodForm.jsx</code><br/>"
        "• <b>Cartographic SVG Canvas:</b> <code>food-rescue-frontend/src/components/volunteer/MapView.jsx</code><br/>"
        "• <b>Colab Training Dataset:</b> Hugging Face <code>SohlHealth/enhanced-indian-food-classification</code><br/>"
        "• <b>Database DDL & Spatial Query Reference:</b> <code>audit_artifacts/Database_Schema_Reference.md</code><br/>"
        "• <b>API Endpoint Inventory:</b> <code>audit_artifacts/API_Endpoint_Inventory.md</code><br/>"
        "• <b>Prioritized Technical Roadmap:</b> <code>audit_artifacts/Future_Development_Roadmap.md</code>",
        styles['AuditBody']
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"SUCCESS: Generated {output_pdf_path} ({os.path.getsize(output_pdf_path)} bytes)")

if __name__ == '__main__':
    build_pdf()

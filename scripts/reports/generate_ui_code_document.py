import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

FONT_PROSE = 'Times New Roman'
FONT_CODE = 'Consolas'
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE_DIR = os.path.join(ROOT_DIR, "frontend")
OUTPUT_DOCX = os.path.join(ROOT_DIR, "docs", "reports", "ResQ_Food_Frontend_UI_Code_Documentation.docx")

# Helper utilities for Word XML styling
def set_cell_bg(cell, fill_hex):
    tcPr = cell._element.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>\n'
        f'  <w:top w:w="{top}" w:type="dxa"/>\n'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>\n'
        f'  <w:left w:w="{left}" w:type="dxa"/>\n'
        f'  <w:right w:w="{right}" w:type="dxa"/>\n'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def set_table_borders(table, color="CBD5E1", sz="4"):
    tblPr = table._element.xpath('w:tblPr')
    if tblPr:
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>\n'
            f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>\n'
            f'</w:tblBorders>'
        )
        tblPr[0].append(borders)

def apply_font(run, name=FONT_PROSE, size=11, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color

def add_module_heading(doc, mod_num, title, overview):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"MODULE {mod_num}: {title.upper()}")
    apply_font(r, size=15, bold=True, color=RGBColor(21, 128, 61))  # Primary ResQ Emerald

    p_ov = doc.add_paragraph()
    p_ov.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_ov.paragraph_format.space_before = Pt(0)
    p_ov.paragraph_format.space_after = Pt(8)
    p_ov.paragraph_format.line_spacing = 1.35
    r_ov = p_ov.add_run(overview)
    apply_font(r_ov, size=11, italic=False, color=RGBColor(30, 41, 59))

def add_submodule_heading(doc, code, title, summary):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"{code} — {title}")
    apply_font(r, size=13, bold=True, color=RGBColor(15, 23, 42))

    p_sum = doc.add_paragraph()
    p_sum.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_sum.paragraph_format.space_before = Pt(0)
    p_sum.paragraph_format.space_after = Pt(6)
    p_sum.paragraph_format.line_spacing = 1.25
    r_sum = p_sum.add_run(summary)
    apply_font(r_sum, size=10.5, italic=True, color=RGBColor(71, 85, 105))

def add_code_file_block(doc, rel_path, module_name, submodule_name, used_for):
    full_path = os.path.join(BASE_DIR, rel_path.replace("/", os.sep))
    if not os.path.exists(full_path):
        print(f"WARNING: Missing UI file {full_path}")
        return 0

    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
        code_text = f.read()
    lines = code_text.splitlines()
    line_count = len(lines)

    # Metadata Header Box (2-column compact table)
    tbl_meta = doc.add_table(rows=4, cols=2)
    tbl_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_meta, color="94A3B8", sz="4")

    meta_rows = [
        ("UI File Path", f"frontend/{rel_path} ({line_count} lines)"),
        ("Module", module_name),
        ("Submodule", submodule_name),
        ("Used For", used_for),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        c0, c1 = tbl_meta.rows[idx].cells[0], tbl_meta.rows[idx].cells[1]
        c0.width = Inches(1.4)
        c1.width = Inches(5.3)
        set_cell_bg(c0, "ECFDF5" if idx == 0 else "F8FAFC")
        set_cell_bg(c1, "FFFFFF")
        set_cell_margins(c0, top=45, bottom=45, left=90, right=90)
        set_cell_margins(c1, top=45, bottom=45, left=90, right=90)

        p0 = c0.paragraphs[0]
        p1 = c1.paragraphs[0]
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        p0.paragraph_format.line_spacing = 1.1
        p1.paragraph_format.line_spacing = 1.1

        apply_font(p0.add_run(k), size=9.5, bold=True, color=RGBColor(22, 101, 52) if idx == 0 else RGBColor(30, 41, 59))
        apply_font(p1.add_run(v), name=FONT_CODE if idx == 0 else FONT_PROSE, size=9.5, bold=(idx == 0))

    # Code container box (1x1 bordered shaded table for clean formatting across pages)
    tbl_code = doc.add_table(rows=1, cols=1)
    tbl_code.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_code, color="CBD5E1", sz="4")
    cell = tbl_code.rows[0].cells[0]
    cell.width = Inches(6.7)
    set_cell_bg(cell, "F8FAFC")
    set_cell_margins(cell, top=80, bottom=80, left=100, right=100)

    # Numbered lines for readability
    numbered_lines = [f"{i+1:03d} | {ln}" for i, ln in enumerate(lines)]
    p_code = cell.paragraphs[0]
    p_code.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_code.paragraph_format.space_before = Pt(0)
    p_code.paragraph_format.space_after = Pt(0)
    p_code.paragraph_format.line_spacing = 1.05
    r_code = p_code.add_run("\n".join(numbered_lines))
    apply_font(r_code, name=FONT_CODE, size=8.0, color=RGBColor(15, 23, 42))

    p_gap = doc.add_paragraph()
    p_gap.paragraph_format.space_before = Pt(0)
    p_gap.paragraph_format.space_after = Pt(6)
    return line_count

# Complete structured inventory of ALL Frontend UI files grouped by Module -> Submodule
UI_STRUCTURE = [
    {
        "module_num": 1,
        "module_name": "Application Core, Configuration, Routing & Authentication",
        "overview": "Establishes the foundational React 19 + Vite runtime, Tailwind CSS design tokens, root browser routing across all four user portals, persistent JWT authentication state, and interactive Sign-In / Registration user interfaces.",
        "submodules": [
            {
                "code": "1.1",
                "title": "Submodule 1A: Application Entry, Configuration & Global Styles",
                "summary": "Initializes the HTML shell, Tailwind CSS theme palette, root ReactDOM mount, global CSS animations/Leaflet overrides, and role-based application router.",
                "files": [
                    ("index.html", "Root HTML Document Entry", "Provides the browser root <div id='root'> container, UTF-8 viewport metadata, and Vite module bootstrap script /src/main.jsx."),
                    ("tailwind.config.js", "Tailwind CSS Theme Config", "Defines custom ResQ emerald primary color scale (#22c55e, #16a34a), amber accent colors, and Inter font family across all UI components."),
                    ("src/main.jsx", "React Root Mount", "Mounts the root <App /> component into the browser DOM using React 19 createRoot inside StrictMode and imports index.css."),
                    ("src/App.jsx", "Master Application Router & RBAC Redirect", "Wraps the application in AuthProvider and BrowserRouter; maps /login, /register, /donor/*, /ngo/*, /volunteer/*, and /admin/* routes with role-based ProtectedRoute guards."),
                    ("src/index.css", "Tailwind Global Directives", "Imports Tailwind base, components, and utilities along with default smooth font-smoothing styles."),
                    ("src/App.css", "Application & Leaflet Custom Styles", "Contains global layout styling, custom scrollbar aesthetics, and Leaflet OpenStreetMap z-index/marker styling overrides.")
                ]
            },
            {
                "code": "1.2",
                "title": "Submodule 1B: Authentication State Context & Route Guards",
                "summary": "Manages client-side JWT token caching, user profile persistence, one-click evaluator demo sign-in credentials, and protected route enforcement.",
                "files": [
                    ("src/context/AuthContext.jsx", "Global Auth Context Provider", "Stores user & JWT token state in localStorage, exposes login(), register(), logout(), quickDemoLogin(), and validates sessions on page reload."),
                    ("src/components/common/ProtectedRoute.jsx", "Role-Based Route Guard Wrapper", "Intercepts navigation to protected routes; verifies authentication and checks allowedRoles (DONOR, NGO, VOLUNTEER, ADMIN), redirecting unauthorized users.")
                ]
            },
            {
                "code": "1.3",
                "title": "Submodule 1C: Authentication UI Pages (Login & Registration)",
                "summary": "User-facing sign-in and account creation interfaces supporting credential forms, role selection tabs, and one-click evaluator portal shortcuts.",
                "files": [
                    ("src/pages/auth/LoginPage.jsx", "User Sign-In UI Page", "Renders email/password sign-in form, error banners, and One-Click Evaluator Demo Sign-In buttons for Donor, NGO, Volunteer, and Admin portals."),
                    ("src/pages/auth/RegisterPage.jsx", "New Account Registration UI Page", "Provides interactive role selector tabs (Food Donor, NGO / Shelter, Volunteer), organization input fields, password validation, and registration dispatch.")
                ]
            }
        ]
    },
    {
        "module_num": 2,
        "module_name": "Shared UI Components, Unified Navigation & Utilities",
        "overview": "Reusable, accessible UI building blocks, shared sidebar navigation across roles, and formatting helpers consumed consistently across Donor, NGO, Volunteer, and Admin pages.",
        "submodules": [
            {
                "code": "2.1",
                "title": "Submodule 2A: Reusable UI Primitives & Navigation Framework",
                "summary": "Core design system components ensuring consistent buttons, cards, form inputs, loading spinners, and responsive multi-role sidebar navigation.",
                "files": [
                    ("src/components/common/Button.jsx", "Styled Action Button Primitive", "Reusable button component supporting primary, secondary, danger, and outline Tailwind variants with disabled/loading styling."),
                    ("src/components/common/Card.jsx", "Elevated Container Card Primitive", "Provides standardized white surface card container with rounded corners, subtle border, and responsive padding."),
                    ("src/components/common/Input.jsx", "Form Text Input Primitive", "Forward-ref form input component with integrated label, error message rendering, and consistent focus ring styling."),
                    ("src/components/common/Loader.jsx", "Animated Loading Spinner", "Displays an animated Tailwind SVG spinner during asynchronous page loads or API fetches."),
                    ("src/components/common/Sidebar.jsx", "Unified Multi-Role Navigation Sidebar", "Renders dynamic menu links per role (Donor, NGO, Volunteer), portal switcher buttons for quick testing, mobile drawer support, and Sign Out button.")
                ]
            },
            {
                "code": "2.2",
                "title": "Submodule 2B: Frontend Constants & Formatters",
                "summary": "Shared enumeration constants and presentation helper functions for dates and donation status color pills.",
                "files": [
                    ("src/utils/constants.js", "Donation Status Constants", "Defines canonical UI status enum constants (DONATION_STATUS: Posted, Matched, Delivered, Cancelled) used across filters and badges."),
                    ("src/utils/formatters.js", "Date & Status Badge Style Helpers", "Provides formatDate() for localized readable timestamps and getStatusColor() returning Tailwind badge classes for each donation state.")
                ]
            }
        ]
    },
    {
        "module_num": 3,
        "module_name": "Food Donor Portal Module & Submodules",
        "overview": "Enables bakeries, restaurants, and institutional kitchens to submit surplus food donations using AI photo categorization, thermal shelf-life calibration, automatic address geocoding, and lifecycle tracking with safe cancellation.",
        "submodules": [
            {
                "code": "3.1",
                "title": "Submodule 3A: Donor Shell Layout, Routing & Header Bar",
                "summary": "Defines the Donor Portal workspace frame, mobile drawer toggling, sub-route mapping, and personalized donor top navbar.",
                "files": [
                    ("src/layouts/DonorLayout.jsx", "Donor Workspace Shell Layout", "Combines persistent Sidebar ('donor'), DonorNavbar, and React Router <Outlet /> within a responsive flex layout."),
                    ("src/routes/DonorRoutes.jsx", "Donor Nested Route Configuration", "Maps /donor (Dashboard), /donor/post (PostFoodPage), /donor/donations (MyDonationsPage), and /donor/donations/:id (DonationDetailPage)."),
                    ("src/components/donor/DonorNavbar.jsx", "Donor Portal Header Navbar", "Displays active donor profile name, organization badge, notification icon, mobile hamburger menu button, and sign-out action.")
                ]
            },
            {
                "code": "3.2",
                "title": "Submodule 3B: Donor Dashboard Overview",
                "summary": "Presents the donor's operational metrics and most recent surplus food submissions upon portal entry.",
                "files": [
                    ("src/pages/donor/DonorDashboard.jsx", "Donor Impact Dashboard UI", "Displays KPI summary cards (Total Donations, Pending Match, Successfully Delivered), '+ Post New Food' CTA button, and 3-card Recent Donations grid.")
                ]
            },
            {
                "code": "3.3",
                "title": "Submodule 3C: Food Posting, AI Classification & Auto-Geocoding",
                "summary": "Handles end-to-end food intake: drag-and-drop photo upload, 18-class AI category confirmation, thermal storage decay calibration, automatic OpenStreetMap address geocoding / GPS detection, and post-submission freshness breakdown.",
                "files": [
                    ("src/pages/donor/PostFoodPage.jsx", "Post Food Page Container", "Orchestrates form submission via donorService.postDonation(), manages loading state, and switches view to FreshnessResultCard upon creation."),
                    ("src/components/donor/PostFoodForm.jsx", "AI + Geocoding Food Intake Form UI", "Implements photo preview + MobileNetV2 category suggestion UI, 18-class confirmation dropdown, storage/cooking time inputs, auto-geocoded pickup address autocomplete, GPS detector, and verified coordinate badge."),
                    ("src/components/donor/FreshnessResultCard.jsx", "Freshness & Urgency Result Summary Card", "Displays computed hybrid freshness percentage bar, safe consumption window hours, urgency tier badge, decay factor breakdown, and navigation links.")
                ]
            },
            {
                "code": "3.4",
                "title": "Submodule 3D: My Donations Management & Tracking Cards",
                "summary": "Enables donors to browse, filter by lifecycle status, and inspect cards for all active and historical donations.",
                "files": [
                    ("src/pages/donor/MyDonationsPage.jsx", "My Donations Filterable Gallery", "Renders status filter tabs (All, Posted, Matched, Delivered) with memoized filtering and responsive DonationCard grid."),
                    ("src/components/donor/DonationCard.jsx", "Individual Donation Summary Card", "Displays food image, title, quantity, expiry timestamp, matched NGO name, DonationStatusBadge, and 'View Details' link."),
                    ("src/components/donor/DonationStatusBadge.jsx", "Status Pill Component", "Renders color-coded pill badge indicating Posted, Matched, Delivered, or Cancelled donation state.")
                ]
            },
            {
                "code": "3.5",
                "title": "Submodule 3E: Donation Detail & Safe Cancellation Workflow",
                "summary": "Full-screen inspection of a single donation listing with in-transit safeguards and modal-driven donor cancellation.",
                "files": [
                    ("src/pages/donor/DonationDetailPage.jsx", "Donation Detail & Cancellation Modal UI", "Displays full donation attributes, handling notes, AI category metadata, and safe cancellation modal with predefined cancellation reasons (blocked if Picked Up).")
                ]
            }
        ]
    },
    {
        "module_num": 4,
        "module_name": "NGO Operations Portal Module & Submodules",
        "overview": "Equips charitable trusts and orphanages with real-time food triage alerts, dynamic multi-tier Haversine radius filters (5 km -> 15 km -> 25 km), one-click acceptance/failover rerouting, and historical receipt logs.",
        "submodules": [
            {
                "code": "4.1",
                "title": "Submodule 4A: NGO Shell Layout, Routing & Header Bar",
                "summary": "Provides the NGO portal shell frame, sub-route definitions, and NGO organization header bar.",
                "files": [
                    ("src/layouts/NGOLayout.jsx", "NGO Workspace Shell Layout", "Wraps Sidebar ('ngo'), NGONavbar, and nested NGO <Outlet /> pages."),
                    ("src/routes/NGORoutes.jsx", "NGO Nested Route Configuration", "Maps /ngo (NGODashboard), /ngo/matches (MatchedDonationsPage), and /ngo/history (DonationHistoryPage)."),
                    ("src/components/ngo/NGONavbar.jsx", "NGO Portal Header Navbar", "Displays shelter representative name, NGO organization title, unread alert dot, and logout button.")
                ]
            },
            {
                "code": "4.2",
                "title": "Submodule 4B: NGO Operations Dashboard",
                "summary": "Summarizes pending local rescue matches, daily acceptances, monthly kg volume received, and urgent nearby offers.",
                "files": [
                    ("src/pages/ngo/NGODashboard.jsx", "NGO Operations Dashboard UI", "Displays 3 color-coded metric cards (Pending Matches, Accepted Today, Total Received) and a 3-card Urgent Matches preview queue.")
                ]
            },
            {
                "code": "4.3",
                "title": "Submodule 4C: Matched Donations Queue & Dynamic Radius Controls",
                "summary": "Interactive multi-tier spatial rescue queue enabling NGOs to filter by radius tier (5/15/25 km), evaluate freshness urgency, and accept or decline donations (triggering automated failover rerouting).",
                "files": [
                    ("src/pages/ngo/MatchedDonationsPage.jsx", "Matched Donations Multi-Tier Queue UI", "Provides dynamic Haversine tier filter pills (All Dynamic Tiers, Local 5 km, Expanded 15 km, Regional 25 km) and MatchedDonationCard grid."),
                    ("src/components/ngo/MatchedDonationCard.jsx", "Interactive Rescue Match Card", "Renders expansion tier badge, food photo, UrgencyBadge, distance km, expiry countdown, Accept/Reject actions, and auto-reroute confirmation banner."),
                    ("src/components/ngo/AcceptRejectButtons.jsx", "Accept & Decline Action Controls", "Renders dual action buttons ('Accept Donation' and 'Decline') with loading lock state during API mutation."),
                    ("src/components/ngo/UrgencyBadge.jsx", "Perishability Urgency Indicator Badge", "Displays High/Medium/Low urgency color pill indicating shelf-life priority.")
                ]
            },
            {
                "code": "4.4",
                "title": "Submodule 4D: NGO Historical Food Receipts",
                "summary": "Auditable tabular history of past food deliveries accepted and received by the welfare shelter.",
                "files": [
                    ("src/pages/ngo/DonationHistoryPage.jsx", "NGO Receipt History Table UI", "Displays filterable tabular compliance history with receipt date, donor organization, food type, quantity, and status badges.")
                ]
            }
        ]
    },
    {
        "module_num": 5,
        "module_name": "Volunteer Courier Logistics Module & Submodules",
        "overview": "Provides community couriers with real-time availability controls, simulated or live rescue dispatch acceptance, interactive OpenStreetMap/Leaflet waypoint navigation with live browser GPS broadcasting, stage progression, and delivery history logs.",
        "submodules": [
            {
                "code": "5.1",
                "title": "Submodule 5A: Volunteer Shell Layout, Routing & Header Bar",
                "summary": "Configures the Volunteer Portal workspace layout, navigation routes, and courier rating/profile header bar.",
                "files": [
                    ("src/layouts/VolunteerLayout.jsx", "Volunteer Workspace Shell Layout", "Renders Sidebar ('volunteer'), VolunteerNavbar, and nested Volunteer pages."),
                    ("src/routes/VolunteerRoutes.jsx", "Volunteer Nested Route Configuration", "Maps /volunteer (VolunteerDashboard), /volunteer/active (ActivePickupPage), and /volunteer/history (DeliveryHistoryPage)."),
                    ("src/components/volunteer/VolunteerNavbar.jsx", "Volunteer Portal Header Navbar", "Displays courier name, vehicle/rating badge, menu trigger, and logout action.")
                ]
            },
            {
                "code": "5.2",
                "title": "Submodule 5B: Volunteer Dashboard, Availability & Dispatch Modal",
                "summary": "Manages courier online availability status, rescue impact stats, active pickup preview, and incoming assignment request modals.",
                "files": [
                    ("src/pages/volunteer/VolunteerDashboard.jsx", "Volunteer Courier Dashboard UI", "Displays AvailabilityToggle, KPI stat cards (Deliveries, Distance Covered, Active Pickups, Meals Rescued), AssignedPickupCard, and 'Simulate New Assignment' test trigger."),
                    ("src/components/volunteer/AvailabilityToggle.jsx", "Online / Offline Courier Toggle Switch", "Interactive switch toggling courier dispatch eligibility with live visual status banner."),
                    ("src/components/volunteer/AssignedPickupCard.jsx", "Active Rescue Mission Preview Card", "Summarizes current pickup & NGO dropoff addresses, item quantity, distance, ETA, and quick button to open live map navigation."),
                    ("src/components/volunteer/PickupRequestModal.jsx", "Incoming Assignment Alert Modal", "Full-screen alert dialog displaying new nearest-neighbor pickup request details, donor/NGO waypoints, and Accept/Decline actions.")
                ]
            },
            {
                "code": "5.3",
                "title": "Submodule 5C: Active Pickup Navigation & Live Leaflet GPS Map",
                "summary": "Core courier navigation workspace featuring live OpenStreetMap cartography, geolocation GPS telemetry streaming, route focus toggles, turn-by-turn steps, and pickup/delivery stage completion.",
                "files": [
                    ("src/pages/volunteer/ActivePickupPage.jsx", "Active Delivery Navigation Page UI", "Integrates DeliveryStepper, interactive MapView, RouteSummaryCard, donor/NGO contact cards, 'Confirm Pickup' / 'Confirm Delivery' stage buttons, and Mission Accomplished success modal."),
                    ("src/components/volunteer/MapView.jsx", "Live Leaflet OpenStreetMap & GPS Tracker", "Initializes interactive Leaflet OSM map, renders custom courier/donor/NGO markers, dashed polyline route legs, browser navigator.geolocation.watchPosition live GPS tracking, backend telemetry POSTs, and focus camera controls."),
                    ("src/components/volunteer/RouteSummaryCard.jsx", "Turn-by-Turn Route Breakdown Card", "Displays leg-by-leg route steps (Courier -> Donor Pickup -> NGO Dropoff) with distances, ETAs, and active step highlights."),
                    ("src/components/volunteer/DeliveryStepper.jsx", "3-Stage Delivery Progress Stepper", "Visual progress stepper tracking ASSIGNED -> PICKED_UP -> DELIVERED milestones.")
                ]
            },
            {
                "code": "5.4",
                "title": "Submodule 5D: Volunteer Delivery History",
                "summary": "Displays the courier's completed rescue logs, cumulative kilometers covered, and status filtering.",
                "files": [
                    ("src/pages/volunteer/DeliveryHistoryPage.jsx", "Volunteer Past Deliveries Log UI", "Renders status filter tabs (All, Delivered, Cancelled) and structured delivery record cards/tables with distances and transit durations.")
                ]
            }
        ]
    },
    {
        "module_num": 6,
        "module_name": "System Administration HQ Module & Submodules",
        "overview": "Provides platform administrators with centralized governance tools, network-wide KPI dashboards, stakeholder role verification & account controls, master donation audit logs, and real-time infrastructure health telemetry.",
        "submodules": [
            {
                "code": "6.1",
                "title": "Submodule 6A: Admin Shell Layout & Routing",
                "summary": "Dedicated purple-accented administrative workspace layout with sidebar navigation, portal switcher, and nested route bindings.",
                "files": [
                    ("src/layouts/AdminLayout.jsx", "Admin HQ Workspace Shell Layout", "Implements custom admin navigation sidebar (Platform Overview, User Directory, Donation Audit Log, System Health), mobile drawer, and top Admin header bar."),
                    ("src/routes/AdminRoutes.jsx", "Admin Nested Route Configuration", "Maps /admin (AdminDashboard), /admin/users (AdminUsersPage), /admin/donations (AdminAuditLogPage), and /admin/system (AdminSystemPage).")
                ]
            },
            {
                "code": "6.2",
                "title": "Submodule 6B: Platform Overview & Impact KPIs",
                "summary": "Aggregates real-time food recovery metrics, environmental CO2 savings estimates, user role distribution, and recent activity feed.",
                "files": [
                    ("src/pages/admin/AdminDashboard.jsx", "Admin KPI & Impact Overview UI", "Displays KPI cards (Rescues Delivered, Active Missions, Meals Rescued, CO2 Saved), stakeholder counts, recent donation stream, and manual refresh trigger.")
                ]
            },
            {
                "code": "6.3",
                "title": "Submodule 6C: Stakeholder User Directory & Verification",
                "summary": "Enables administrators to search, filter by role, and activate/suspend Donor, NGO, Volunteer, and Admin accounts.",
                "files": [
                    ("src/pages/admin/AdminUsersPage.jsx", "Admin User Management Table UI", "Provides role filter tabs (ALL, DONOR, NGO, VOLUNTEER, ADMIN), search input, role badges, and one-click Active/Suspended toggle controls.")
                ]
            },
            {
                "code": "6.4",
                "title": "Submodule 6D: Master Food Rescue Audit Log",
                "summary": "Global oversight table for inspecting every donation lifecycle state across the platform with administrative removal capability.",
                "files": [
                    ("src/pages/admin/AdminAuditLogPage.jsx", "Admin Master Donation Audit Log UI", "Renders status filter tabs (All, Posted, Matched, Picked Up, Delivered), search bar, complete donation ledger, and delete confirmation action.")
                ]
            },
            {
                "code": "6.5",
                "title": "Submodule 6E: System Diagnostics & Architectural Health",
                "summary": "Displays runtime status indicators for the FastAPI engine, PostgreSQL 18 database connection, MobileNetV2 pipeline, and ping diagnostics.",
                "files": [
                    ("src/pages/admin/AdminSystemPage.jsx", "Admin System Health Telemetry UI", "Renders Backend Infrastructure card, AI/ML Model Health card, JWT Security diagnostics, and 'Ping Services' health refresh button.")
                ]
            }
        ]
    },
    {
        "module_num": 7,
        "module_name": "Frontend Custom Hooks & Client API Service Layer",
        "overview": "Encapsulates all client-side state hooks, Axios HTTP interceptors, request payload normalizers, offline fallback adapters, AI image/freshness callers, and OpenStreetMap geocoding clients used exclusively by the UI.",
        "submodules": [
            {
                "code": "7.1",
                "title": "Submodule 7A: Custom React Data Hooks",
                "summary": "Reusable stateful hooks bridging React UI pages with backend service layers, managing loading/error lifecycles and optimistic state updates.",
                "files": [
                    ("src/hooks/useDonations.js", "Donor Donations Data Hook", "Fetches and manages the donor's donation list with loading and error states via donorService.getAllDonations()."),
                    ("src/hooks/useMatchedDonations.js", "NGO Matched Donations Hook", "Fetches geospatial matched donations parameterized by radiusKm filter and exposes refetch() callback."),
                    ("src/hooks/useVolunteerPickups.js", "Volunteer Mission State Hook", "Manages courier availability, rescue stats, active pickup polling, simulated assignment triggers, accept/decline, and delivery stage updates.")
                ]
            },
            {
                "code": "7.2",
                "title": "Submodule 7B: Axios HTTP Client & Domain Service Adapters",
                "summary": "Handles REST HTTP communication, Bearer JWT header injection, snake_case/camelCase response normalization, offline mock resilience, AI inference calls, and geocoding lookups.",
                "files": [
                    ("src/services/api.js", "Configured Axios Instance", "Sets base API URL from VITE_API_BASE_URL and registers request interceptor attaching Authorization: Bearer <token> from localStorage."),
                    ("src/services/authService.js", "Authentication Client Service", "Wraps /auth/login, /auth/register, /auth/me, and local logout cache clearing."),
                    ("src/services/donorService.js", "Donor Portal Client Service", "Normalizes donation schemas (including pickupLat/pickupLng), creates donations, triggers freshness breakdown & NGO queue sync, and handles cancellation."),
                    ("src/services/ngoService.js", "NGO Portal Client Service", "Calls /ngo/profile, /ngo/matches with dynamic radius parameter, accept/reject failover routes, and receipt history with graceful mock fallback."),
                    ("src/services/volunteerService.js", "Volunteer Courier Client Service", "Interfaces with /volunteer/profile, /stats, /active, /accept, /update-stage, /history, and local mission simulation state."),
                    ("src/services/adminService.js", "Admin HQ Client Service", "Fetches platform metrics (/admin/metrics), stakeholder directories (/admin/users), status toggles, and global donation audits."),
                    ("src/services/aiService.js", "AI Vision & Freshness Client Service", "Posts multipart image files to /ai/classify-food and storage/time payloads to /ai/estimate-freshness."),
                    ("src/services/geocodingService.js", "OpenStreetMap Geocoding Client Service", "Queries /geocoding/search for address autocomplete coordinates and /geocoding/reverse for GPS-to-address conversion."),
                    ("src/services/mockData.js", "Offline Resilience Fallback Data", "Provides structured demonstration donor profile and sample donation records if the local network or database is temporarily unreachable.")
                ]
            }
        ]
    }
]

def build_document():
    print("Building Frontend UI Source Code Documentation (.docx)...")
    doc = docx.Document()

    # Configure A4 page & clean readable margins (0.75 in sides to give code blocks ample width)
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.8)
    sec.bottom_margin = Inches(0.8)
    sec.left_margin = Inches(0.85)
    sec.right_margin = Inches(0.75)

    # Normal style defaults
    normal = doc.styles['Normal']
    normal.font.name = FONT_PROSE
    normal.font.size = Pt(11)

    # Footer with page number
    p_ft = sec.footer.paragraphs[0]
    p_ft.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ft.text = "ResQ Food Platform — Frontend UI Source Code Documentation   |   Page "
    for r in p_ft.runs:
        apply_font(r, size=9, color=RGBColor(100, 116, 139))
    r_pg = p_ft.add_run()
    apply_font(r_pg, size=9, bold=True, color=RGBColor(30, 41, 59))
    r_pg._r.append(parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="PAGE"/>'))

    # ---------------- COVER PAGE ----------------
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(36)
    p_top.paragraph_format.space_after = Pt(6)
    apply_font(p_top.add_run("AI-POWERED FOOD RESCUE PLATFORM (ResQ Food)"), size=14, bold=True, color=RGBColor(21, 128, 61))

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(12)
    p_title.paragraph_format.line_spacing = 1.2
    apply_font(p_title.add_run("COMPLETE FRONTEND UI\nSOURCE CODE DOCUMENTATION"), size=22, bold=True, color=RGBColor(15, 23, 42))

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(6)
    p_sub.paragraph_format.space_after = Pt(24)
    apply_font(p_sub.add_run("Organized by Modules & Submodules with File-Level Architectural Descriptions\n(React 19 • Vite • Tailwind CSS • Leaflet OpenStreetMap — Frontend UI Only)"), size=12, italic=True, color=RGBColor(71, 85, 105))

    # Scope summary box on cover
    tbl_cov = doc.add_table(rows=5, cols=2)
    tbl_cov.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_cov, color="CBD5E1", sz="6")
    cov_items = [
        ("Project Name", "ResQ Food — AI-Powered Surplus Food Rescue Platform"),
        ("Documentation Scope", "Strictly Frontend User Interface Source Code (No Backend Code)"),
        ("Technology Stack", "React 19, React Router DOM, Tailwind CSS, Axios, Leaflet OSM, React Icons"),
        ("Total UI Modules", "7 Top-Level Modules / 19 Submodules / 67 Source & Config Files"),
        ("Submitted By", "NIRANJAN S — Department of Computer Science and Engineering (MIT)")
    ]
    for i, (k, v) in enumerate(cov_items):
        c0, c1 = tbl_cov.rows[i].cells[0], tbl_cov.rows[i].cells[1]
        c0.width = Inches(2.0)
        c1.width = Inches(4.5)
        set_cell_bg(c0, "ECFDF5")
        set_cell_bg(c1, "FFFFFF")
        set_cell_margins(c0, 90, 90, 120, 120)
        set_cell_margins(c1, 90, 90, 120, 120)
        apply_font(c0.paragraphs[0].add_run(k), size=10.5, bold=True, color=RGBColor(22, 101, 52))
        apply_font(c1.paragraphs[0].add_run(v), size=10.5, bold=(i == 1))

    doc.add_page_break()

    # ---------------- MASTER INDEX TABLE ----------------
    p_idx_h = doc.add_paragraph()
    p_idx_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_idx_h.paragraph_format.space_before = Pt(0)
    p_idx_h.paragraph_format.space_after = Pt(10)
    apply_font(p_idx_h.add_run("MASTER MODULE & SUBMODULE UI CODE DIRECTORY"), size=15, bold=True, color=RGBColor(15, 23, 42))

    p_idx_sub = doc.add_paragraph()
    p_idx_sub.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_idx_sub.paragraph_format.space_after = Pt(10)
    apply_font(p_idx_sub.add_run("The table below catalogs every frontend UI source code file included in this project, mapping each file to its parent module, functional submodule, and specific UI responsibility. Strictly client-side UI files are listed."), size=10.5)

    # Flatten rows for index table
    index_rows = []
    for mod in UI_STRUCTURE:
        for sub in mod["submodules"]:
            for rel_path, role_title, desc in sub["files"]:
                index_rows.append((f"M{mod['module_num']} ({sub['code']})", rel_path, role_title, desc))

    tbl_idx = doc.add_table(rows=len(index_rows) + 1, cols=4)
    tbl_idx.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_idx, color="CBD5E1", sz="4")
    idx_headers = ["Module / Sub", "Frontend File Path", "Component / Purpose", "Module Responsibility"]
    idx_widths = [0.95, 1.95, 1.45, 2.35]

    for c_i, h_txt in enumerate(idx_headers):
        cell = tbl_idx.rows[0].cells[c_i]
        cell.width = Inches(idx_widths[c_i])
        set_cell_bg(cell, "15803D")
        set_cell_margins(cell, 70, 70, 80, 80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        apply_font(p.add_run(h_txt), size=9.5, bold=True, color=RGBColor(255, 255, 255))

    for r_i, row_vals in enumerate(index_rows):
        bg = "FFFFFF" if r_i % 2 == 0 else "F8FAFC"
        for c_i, val in enumerate(row_vals):
            cell = tbl_idx.rows[r_i + 1].cells[c_i]
            cell.width = Inches(idx_widths[c_i])
            set_cell_bg(cell, bg)
            set_cell_margins(cell, 45, 45, 70, 70)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            apply_font(p.add_run(val), name=FONT_CODE if c_i == 1 else FONT_PROSE, size=8.5 if c_i == 1 else 9.0, bold=(c_i == 0))

    doc.add_page_break()

    # ---------------- MODULE SECTIONS & CODE BLOCKS ----------------
    total_files_rendered = 0
    total_lines_rendered = 0

    for mod in UI_STRUCTURE:
        add_module_heading(doc, mod["module_num"], mod["module_name"], mod["overview"])
        for sub in mod["submodules"]:
            add_submodule_heading(doc, sub["code"], sub["title"], sub["summary"])
            for rel_path, role_title, desc in sub["files"]:
                used_for_full = f"[{role_title}] — {desc}"
                lines_added = add_code_file_block(
                    doc,
                    rel_path=rel_path,
                    module_name=f"Module {mod['module_num']}: {mod['module_name']}",
                    submodule_name=sub["title"],
                    used_for=used_for_full
                )
                if lines_added > 0:
                    total_files_rendered += 1
                    total_lines_rendered += lines_added
        doc.add_page_break()

    print(f"Saving {OUTPUT_DOCX}...")
    doc.save(OUTPUT_DOCX)
    size_kb = os.path.getsize(OUTPUT_DOCX) / 1024.0
    print(f"DONE! Rendered {total_files_rendered} UI files ({total_lines_rendered} source lines). File size: {size_kb:.1f} KB")

if __name__ == "__main__":
    build_document()

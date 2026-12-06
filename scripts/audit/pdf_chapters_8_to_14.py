# -*- coding: utf-8 -*-
"""
pdf_chapters_8_to_14.py - Content builder for Chapters 8 through 14.
Provides exhaustive documentation of:
- Chapter 8: 18-Class MobileNetV2 DL Cooked Food Recognition Model
- Chapter 9: Hybrid Freshness & Kinetic Decay Estimation Engine
- Chapter 10: Credentials & Environment Variable Security Inventory (Strictly Redacted)
- Chapter 11: Authentication, RBAC & Cybersecurity Vulnerability Audit
- Chapter 12: Third-Party Services & External Integrations
- Chapter 13: Complete Application Workflows & State Machine Architecture
- Chapter 14: Technology Stack & Dependency Analysis
"""

import os
from reportlab.platypus import Paragraph, Spacer, PageBreak, Image, HRFlowable, Table, TableStyle
from reportlab.lib import colors
from pdf_styles import (
    PRINTABLE_WIDTH, COLOR_PRIMARY, COLOR_PRIMARY_DARK, COLOR_NAVY,
    COLOR_SLATE_MID, COLOR_SLATE_LIGHT, COLOR_BORDER, COLOR_PURPLE, COLOR_AMBER,
    make_callout, make_styled_table, make_code_box
)

def build_chapters_8_to_14(styles, figures_dir):
    story = []

    # =========================================================================
    # CHAPTER 8: AI MODELS AND DEEP LEARNING ARCHITECTURE
    # =========================================================================
    story.append(Paragraph("Chapter 8: AI Subsystem: 18-Class Deep Learning Recognition Model", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=10))

    story.append(Paragraph("8.1 Model Provenance, Architecture & Verified Metrics", styles['SectionHeading']))
    story.append(Paragraph(
        "The ResQ visual intelligence subsystem is powered by a transfer-learning convolutional neural network built on <b>MobileNetV2</b>. "
        "The model was developed, fine-tuned, and exported from a cloud-hosted <b>Google Colab</b> GPU runtime into the native Keras 3 format. "
        "The model binary was securely transferred into the project repository at <code>server/app/ai/models/best_food_model_18class.keras</code> (9,897,333 bytes) "
        "accompanied by its verified metadata specification <code>model_metadata.json</code>.<br/><br/>"
        "<b>Rigorous Verification Check:</b> The model input tensor was verified as <code>(None, 224, 224, 3)</code> with an RGB color channel format, "
        "and the output classification head is a dense Softmax layer yielding a probability distribution across <code>(None, 18)</code> discrete food classes. "
        "Across an untouched test set of <b>958 images</b>, the model achieved a verified test accuracy of <b>83.19%</b>.",
        styles['AuditBody']
    ))
    story.append(Spacer(1, 6))

    # 18-Class Index Order Table
    story.append(Paragraph("8.2 Verified 18-Class Class Mapping & Index Ordering", styles['SubSectionHeading']))
    story.append(Paragraph(
        "Softmax output indices map deterministically to the 18 trained food classes in the exact order recorded in <code>model_metadata.json</code>. "
        "Any alteration of this array index would corrupt model inference:",
        styles['AuditBody']
    ))

    class_table_data = [
        [Paragraph("<b>Index</b>", styles['TableHeader']), Paragraph("<b>Food Class Identifier</b>", styles['TableHeader']), Paragraph("<b>Display Label</b>", styles['TableHeader']), Paragraph("<b>Index</b>", styles['TableHeader']), Paragraph("<b>Food Class Identifier</b>", styles['TableHeader']), Paragraph("<b>Display Label</b>", styles['TableHeader'])],
        [Paragraph("0", styles['TableCellBold']), Paragraph("<code>chole_bhature</code>", styles['TableCell']), Paragraph("Chole Bhature", styles['TableCell']), Paragraph("9", styles['TableCellBold']), Paragraph("<code>fried_rice</code>", styles['TableCell']), Paragraph("Fried Rice", styles['TableCell'])],
        [Paragraph("1", styles['TableCellBold']), Paragraph("<code>dal_makhani</code>", styles['TableCell']), Paragraph("Dal Makhani", styles['TableCell']), Paragraph("10", styles['TableCellBold']), Paragraph("<code>pav_bhaji</code>", styles['TableCell']), Paragraph("Pav Bhaji", styles['TableCell'])],
        [Paragraph("2", styles['TableCellBold']), Paragraph("<code>idli</code>", styles['TableCell']), Paragraph("Idli", styles['TableCell']), Paragraph("11", styles['TableCellBold']), Paragraph("<code>butter_naan</code>", styles['TableCell']), Paragraph("Butter Naan", styles['TableCell'])],
        [Paragraph("3", styles['TableCellBold']), Paragraph("<code>chapati</code>", styles['TableCell']), Paragraph("Chapati", styles['TableCell']), Paragraph("12", styles['TableCellBold']), Paragraph("<code>momos</code>", styles['TableCell']), Paragraph("Momos", styles['TableCell'])],
        [Paragraph("4", styles['TableCellBold']), Paragraph("<code>samosa</code>", styles['TableCell']), Paragraph("Samosa", styles['TableCell']), Paragraph("13", styles['TableCellBold']), Paragraph("<code>burger</code>", styles['TableCell']), Paragraph("Burger", styles['TableCell'])],
        [Paragraph("5", styles['TableCellBold']), Paragraph("<code>masala_dosa</code>", styles['TableCell']), Paragraph("Masala Dosa", styles['TableCell']), Paragraph("14", styles['TableCellBold']), Paragraph("<code>kaathi_rolls</code>", styles['TableCell']), Paragraph("Kaathi Rolls", styles['TableCell'])],
        [Paragraph("6", styles['TableCellBold']), Paragraph("<code>dhokla</code>", styles['TableCell']), Paragraph("Dhokla", styles['TableCell']), Paragraph("15", styles['TableCellBold']), Paragraph("<code>pizza</code>", styles['TableCell']), Paragraph("Pizza", styles['TableCell'])],
        [Paragraph("7", styles['TableCellBold']), Paragraph("<code>pakode</code>", styles['TableCell']), Paragraph("Pakode", styles['TableCell']), Paragraph("16", styles['TableCellBold']), Paragraph("<code>white_rice</code>", styles['TableCell']), Paragraph("White Rice", styles['TableCell'])],
        [Paragraph("8", styles['TableCellBold']), Paragraph("<code>kadai_paneer</code>", styles['TableCell']), Paragraph("Kadai Paneer", styles['TableCell']), Paragraph("17", styles['TableCellBold']), Paragraph("<code>biryani</code>", styles['TableCell']), Paragraph("Biryani", styles['TableCell'])],
    ]
    story.append(make_styled_table(class_table_data, [45, 125, 100, 45, 125, 100]))
    story.append(Spacer(1, 8))

    # Closed Set Failure Modes Callout
    closed_set_notice = (
        "<b>Known Closed-Set Classification Boundary:</b> The deep learning model is a closed-set classifier that distributes 100% "
        "of its probability mass across its 18 trained classes. It possesses no trained 'out-of-distribution' or 'unknown food' node.<br/>"
        "• <i>Observed Failure 1:</i> An image of noodles (outside the 18 classes) was predicted as <code>biryani</code> at 64.6% confidence.<br/>"
        "• <i>Observed Failure 2:</i> An image of authentic biryani was predicted as <code>pav_bhaji</code> at 88.6% confidence.<br/>"
        "<b>Architectural Safeguard:</b> The model output is strictly treated as a <b>visual suggestion</b>. The frontend implements a mandatory "
        "<b>Human-in-the-Loop (HITL) confirmation guard</b> requiring the donor to accept the suggestion, choose an alternative match, "
        "or select 'Other / Not Listed' before the donation record is committed to PostgreSQL."
    )
    story.append(make_callout(styles, closed_set_notice, title="CLOSED-SET CLASSIFIER BOUNDARIES & HITL SAFEGUARDS", alert_type="warning"))
    story.append(Spacer(1, 8))

    story.append(Paragraph("8.3 Preprocessing Pipeline & Aspect-Ratio Preservation", styles['SectionHeading']))
    story.append(Paragraph(
        "Standard convolutional network resizing forcibly squashes or stretches rectangular food photographs into 224x224 squares, "
        "distorting aspect ratios and causing feature degradation. In <code>server/app/ai/classifier.py</code>, the backend implements an "
        "<b>aspect-ratio-preserving zero-padding preprocessor</b>:<br/>"
        "1. Determines dominant axis and computes scaling factor: <code>scale = 224.0 / max(width, height)</code>.<br/>"
        "2. Resizes image using high-quality anti-aliased Lanczos filtering (<code>Image.Resampling.LANCZOS</code>).<br/>"
        "3. Pastes the scaled image onto the exact center of a pure black <code>(0, 0, 0)</code> 224x224 canvas.<br/>"
        "4. Applies MobileNetV2 mathematical intensity scaling: <code>(pixel / 127.5) - 1.0</code>, normalizing floats to <code>[-1.0, 1.0]</code>.",
        styles['AuditBody']
    ))
    story.append(Spacer(1, 10))

    # Embed AI Pipeline Diagram
    ai_diag_path = os.path.join(figures_dir, 'diagram_ai_pipeline.png')
    if os.path.exists(ai_diag_path):
        story.append(Image(ai_diag_path, width=PRINTABLE_WIDTH, height=PRINTABLE_WIDTH * 0.60))
        story.append(Paragraph("<i>Figure 8.1: ResQ Two-Stage AI Subsystem (MobileNetV2 Vision Classifier + Kinetic Freshness Engine).</i>", styles['Caption']))

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 9: HYBRID FRESHNESS AND KINETIC DECAY ESTIMATION ENGINE
    # =========================================================================
    story.append(Paragraph("Chapter 9: Hybrid Freshness & Kinetic Decay Estimation Engine", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=10))

    story.append(Paragraph("9.1 Scientific Rationale: Why 2D Vision Cannot Predict Freshness", styles['SectionHeading']))
    story.append(Paragraph(
        "A foundational finding of this software audit is that <b>microbiological food freshness cannot be predicted by 2D computer vision alone</b>. "
        "Bacterial growth kinetics (such as the exponential replication of <i>Salmonella enterica</i>, <i>Escherichia coli</i>, or <i>Bacillus cereus</i>) "
        "occur at the microscopic and biochemical level hours before macro-level visual decay (such as mold colonies, severe slime, or discoloration) "
        "becomes visible on the food surface. A dish of cooked rice or chicken curry can appear visually pristine while harboring lethal enterotoxin loads. "
        "Claiming that a camera photo determines food edibility introduces catastrophic civil and criminal food safety liability.",
        styles['AuditBody']
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("9.2 Multimodal Perishability Formulation", styles['SectionHeading']))
    story.append(Paragraph(
        "To solve this problem responsibly, ResQ implements an industry-standard <b>Hybrid Kinetic Decay Model</b> in "
        "[`server/app/ai/freshness.py`](file:///c:/Users/niran/OneDrive/Desktop/res-q-code/server/app/ai/freshness.py) based on food science principles:",
        styles['AuditBody']
    ))

    freshness_formula_snippet = (
        "# Hybrid Freshness Kinetic Formulation\n"
        "T_effective = T_base / Storage_Modifier\n"
        "decay_ratio = min(1.0, elapsed_hours / T_effective)\n"
        "Freshness_Score = max(5, round((1.0 - (decay_ratio ** 1.15)) * 100))\n"
        "Safe_Window_Hours = max(0.0, T_effective - elapsed_hours)"
    )
    story.append(make_code_box(styles, freshness_formula_snippet))
    story.append(Spacer(1, 8))

    tiers_data = [
        [Paragraph("<b>Perishability Tier</b>", styles['TableHeader']), Paragraph("<b>Baseline Safe Halflife (T_base)</b>", styles['TableHeader']), Paragraph("<b>Food Types & Biological Risk Profile</b>", styles['TableHeader']), Paragraph("<b>Decay Modifier (Cold vs Ambient)</b>", styles['TableHeader'])],
        [
            Paragraph("High Perishability", styles['TableCellBold']),
            Paragraph("6.0 hours ambient (25°C)", styles['TableCell']),
            Paragraph("Cooked gravies, dairy, paneer dishes, cooked rice/biryani (Bacillus cereus risk), cooked meats. High moisture & protein.", styles['TableCell']),
            Paragraph("Refrigerated: 0.35x rate (extends safe window to ~17.1 hrs)", styles['TableCell'])
        ],
        [
            Paragraph("Medium Perishability", styles['TableCellBold']),
            Paragraph("14.0 hours ambient (25°C)", styles['TableCell']),
            Paragraph("Flatbreads (chapati, naan), steamed dumplings (momos), fermented foods (idli, dhokla), pizzas, burgers. Moderate moisture.", styles['TableCell']),
            Paragraph("Refrigerated: 0.35x rate (extends safe window to ~40.0 hrs)", styles['TableCell'])
        ],
        [
            Paragraph("Low Perishability / Dry", styles['TableCellBold']),
            Paragraph("36.0 hours ambient (25°C)", styles['TableCell']),
            Paragraph("Deep-fried dry snacks (samosas, pakode), dry bakery biscuits, whole uncut fresh fruits. Low water activity.", styles['TableCell']),
            Paragraph("Ambient storage: 1.0x rate (ample stability for multi-day triage)", styles['TableCell'])
        ],
    ]
    story.append(make_styled_table(tiers_data, [100, 105, 205, 130]))
    story.append(Spacer(1, 8))

    story.append(Paragraph("9.3 Logistics Urgency Scoring & Mandatory Liability Boundary", styles['SectionHeading']))
    story.append(Paragraph(
        "The calculated safe redistribution window automatically derives an operational triage urgency score (0-100) "
        "governing dispatch priority in the NGO matching queue:<br/>"
        "• <b>CRITICAL (95-99):</b> Safe window &le; 2.0 hours. Immediate volunteer motor dispatch required.<br/>"
        "• <b>HIGH (85):</b> Safe window &le; 4.0 hours. Expedited pickup scheduled within 60 minutes.<br/>"
        "• <b>MEDIUM (65):</b> Safe window &le; 8.0 hours. Standard NGO triage queue.<br/>"
        "• <b>LOW (35):</b> Safe window $> 8.0$ hours. Stable or refrigerated surplus.<br/><br/>"
        "<b>Mandatory Legal Disclaimer:</b> Every API response and UI card explicitly renders: "
        "<i>'This score is an operational logistics triage estimation. Neither deep learning classifiers nor mathematical decay formulas "
        "can verify microbial safety or absence of toxins. Mandatory sensory inspection (smell, temperature, appearance) by the receiving "
        "NGO upon pickup is required prior to consumption.'</i>",
        styles['AuditBody']
    ))

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 10: CREDENTIALS AND ENVIRONMENT CONFIGURATION INVENTORY
    # =========================================================================
    story.append(Paragraph("Chapter 10: Credentials & Environment Variable Security Inventory", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=10))

    story.append(Paragraph("10.1 Environment Configuration Audit (Strictly Redacted)", styles['SectionHeading']))
    story.append(Paragraph(
        "A comprehensive static scan was executed across all configuration files (<code>server/.env</code>, <code>server/.env.example</code>, "
        "and client build definitions). The following inventory records all configuration parameters, their purpose, referenced file paths, "
        "and security classifications. In strict adherence to cybersecurity audit protocols, <b>all raw secrets and credentials are completely redacted</b>:",
        styles['AuditBody']
    ))

    env_table_data = [
        [Paragraph("<b>Variable Identifier</b>", styles['TableHeader']), Paragraph("<b>Purpose & Architectural Usage</b>", styles['TableHeader']), Paragraph("<b>Referenced File</b>", styles['TableHeader']), Paragraph("<b>Security Status & Redacted Value</b>", styles['TableHeader'])],
        [Paragraph("<code>DATABASE_URL</code>", styles['TableCellBold']), Paragraph("PostgreSQL connection DSN including username, password, host, port, and database name.", styles['TableCell']), Paragraph("<code>server/app/database.py</code>", styles['TableCell']), Paragraph("<b>Configured</b><br/><code>[REDACTED — SENSITIVE]</code>", styles['TableCell'])],
        [Paragraph("<code>JWT_SECRET</code>", styles['TableCellBold']), Paragraph("Cryptographic HMAC-SHA256 secret key for signing session tokens.", styles['TableCell']), Paragraph("<code>server/app/routes/auth.py</code>", styles['TableCell']), Paragraph("<b>Configured</b><br/><code>[REDACTED — SENSITIVE]</code>", styles['TableCell'])],
        [Paragraph("<code>JWT_ALGORITHM</code>", styles['TableCellBold']), Paragraph("Cryptographic signature algorithm for JWT encoding (Default: HS256).", styles['TableCell']), Paragraph("<code>server/app/routes/auth.py</code>", styles['TableCell']), Paragraph("<b>Configured</b> (HS256)", styles['TableCell'])],
        [Paragraph("<code>ACCESS_TOKEN_EXPIRE_MINUTES</code>", styles['TableCellBold']), Paragraph("Session token lifespan before requiring re-authentication (Default: 1440 min / 24h).", styles['TableCell']), Paragraph("<code>server/app/routes/auth.py</code>", styles['TableCell']), Paragraph("<b>Configured</b> (1440)", styles['TableCell'])],
        [Paragraph("<code>PORT</code>", styles['TableCellBold']), Paragraph("Uvicorn HTTP listening port (Default: 8000).", styles['TableCell']), Paragraph("<code>server/app/main.py</code>", styles['TableCell']), Paragraph("<b>Configured</b> (8000)", styles['TableCell'])],
        [Paragraph("<code>HOST</code>", styles['TableCellBold']), Paragraph("Uvicorn binding host address (Default: 127.0.0.1).", styles['TableCell']), Paragraph("<code>server/app/main.py</code>", styles['TableCell']), Paragraph("<b>Configured</b> (127.0.0.1)", styles['TableCell'])],
        [Paragraph("<code>VITE_API_BASE_URL</code>", styles['TableCellBold']), Paragraph("Frontend Axios base API gateway URL for asynchronous HTTP dispatch.", styles['TableCell']), Paragraph("<code>food-rescue-frontend/src/services/api.js</code>", styles['TableCell']), Paragraph("<b>Configured</b> (http://127.0.0.1:8000/api)", styles['TableCell'])],
        [Paragraph("<code>VITE_GOOGLE_MAPS_API_KEY</code>", styles['TableCellBold']), Paragraph("Optional Google Maps JavaScript API client key for live GPS mapping.", styles['TableCell']), Paragraph("<code>src/components/volunteer/MapView.jsx</code>", styles['TableCell']), Paragraph("<b>Unset / Optional</b> (Leaflet fallback ready)", styles['TableCell'])],
    ]
    story.append(make_styled_table(env_table_data, [130, 170, 115, 125]))
    story.append(Spacer(1, 10))

    # Gitignore Security Verification
    git_notice = (
        "<b>Source Control Shielding Audit (.gitignore):</b> Inspection of root <code>.gitignore</code> confirms active shielding rules:<br/>"
        "• <code>server/.env</code> and <code>*.env</code> are excluded, preventing credential leakage to public remotes.<br/>"
        "• <code>*.keras</code>, <code>*.h5</code>, and <code>server/app/ai/models/</code> are excluded, shielding binary weights from Git LFS exhaustion.<br/>"
        "• <code>node_modules/</code> and Python <code>__pycache__/</code> are strictly ignored."
    )
    story.append(make_callout(styles, git_notice, title="CREDENTIAL & BINARY LEAKAGE PREVENTION", alert_type="success"))

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 11: AUTHENTICATION, AUTHORIZATION AND CYBERSECURITY AUDIT
    # =========================================================================
    story.append(Paragraph("Chapter 11: Authentication, Authorization & Cybersecurity Audit", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=10))

    story.append(Paragraph("11.1 Authentication & Password Hashing Verification", styles['SectionHeading']))
    story.append(Paragraph(
        "User registration and session management are handled in <code>server/app/routes/auth.py</code>. "
        "User passwords are <b>never stored in plaintext</b>. Passwords undergo salt-and-hash computation using the industry-standard "
        "<b>Bcrypt algorithm</b> via <code>passlib.context.CryptContext(schemes=['bcrypt'])</code>. "
        "During login, passwords are verified using constant-time hash comparison (<code>pwd_context.verify</code>) to mitigate timing attacks.",
        styles['AuditBody']
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("11.2 Role-Based Access Control (RBAC) Matrix", styles['SectionHeading']))
    story.append(Paragraph(
        "Session tokens are transmitted as standard HTTP <code>Authorization: Bearer &lt;token&gt;</code> headers. "
        "The token payload contains the user's subject identifier (<code>sub</code>: email) and claimed platform role. "
        "The following matrix outlines access privileges across all protected resource boundaries:",
        styles['AuditBody']
    ))

    rbac_data = [
        [Paragraph("<b>Resource / Operation</b>", styles['TableHeader']), Paragraph("<b>Donor</b>", styles['TableHeader']), Paragraph("<b>NGO Coordinator</b>", styles['TableHeader']), Paragraph("<b>Volunteer Courier</b>", styles['TableHeader']), Paragraph("<b>Platform Admin</b>", styles['TableHeader'])],
        [Paragraph("Post Food Donation", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold'])],
        [Paragraph("View Matched Triage Queue", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold'])],
        [Paragraph("Accept / Reject NGO Match", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold'])],
        [Paragraph("Accept Delivery Assignment", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold'])],
        [Paragraph("Advance Delivery Stepper", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold'])],
        [Paragraph("Toggle User Active Status", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold'])],
        [Paragraph("Delete Donation Records", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold'])],
        [Paragraph("Access System Diagnostic Health", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#dc2626'>DENIED</font>", styles['TableCellBold']), Paragraph("<font color='#059669'>ALLOWED</font>", styles['TableCellBold'])],
    ]
    story.append(make_styled_table(rbac_data, [140, 95, 105, 105, 95]))

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 12: THIRD-PARTY SERVICES AND EXTERNAL INTEGRATIONS
    # =========================================================================
    story.append(Paragraph("Chapter 12: Third-Party Services & External Integrations", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=10))

    story.append(Paragraph("12.1 Integration Matrix & Operational Status", styles['SectionHeading']))
    story.append(Paragraph(
        "The following table identifies all external platform dependencies, classifying active production integrations "
        "from configured mock abstractions and planned enhancements:",
        styles['AuditBody']
    ))

    integrations_data = [
        [Paragraph("<b>Provider / Service</b>", styles['TableHeader']), Paragraph("<b>Service Category</b>", styles['TableHeader']), Paragraph("<b>Integration Architecture</b>", styles['TableHeader']), Paragraph("<b>Current Implementation Status</b>", styles['TableHeader'])],
        [Paragraph("PostgreSQL Global Dev", styles['TableCellBold']), Paragraph("Relational Database", styles['TableCell']), Paragraph("Native TCP socket via psycopg2 connection pooling on 127.0.0.1:5432.", styles['TableCell']), Paragraph("<font color='#059669'><b>Active / Verified</b></font>", styles['TableCellBold'])],
        [Paragraph("Keras / TensorFlow 2", styles['TableCellBold']), Paragraph("AI Vision Inference", styles['TableCell']), Paragraph("In-process Python execution of MobileNetV2 graph.", styles['TableCell']), Paragraph("<font color='#059669'><b>Active / Verified</b></font>", styles['TableCellBold'])],
        [Paragraph("OpenStreetMap / Leaflet", styles['TableCellBold']), Paragraph("Geospatial Tiles", styles['TableCell']), Paragraph("Free tile rendering for courier route navigation.", styles['TableCell']), Paragraph("<font color='#059669'><b>Ready for Mounting</b></font>", styles['TableCellBold'])],
        [Paragraph("Google Maps Platform", styles['TableCellBold']), Paragraph("Live GPS Tracking", styles['TableCell']), Paragraph("Directions API and JavaScript SDK via @react-google-maps/api.", styles['TableCell']), Paragraph("<font color='#d97706'><b>API Key Optional</b></font>", styles['TableCellBold'])],
        [Paragraph("Twilio Telephony Proxy", styles['TableCellBold']), Paragraph("PII Masked Calling", styles['TableCell']), Paragraph("Masked voice proxy bridging donor kitchen to courier.", styles['TableCell']), Paragraph("<font color='#64748b'>Planned Expansion</font>", styles['TableCellBold'])],
        [Paragraph("AWS S3 / Cloudinary", styles['TableCellBold']), Paragraph("Blob Storage", styles['TableCell']), Paragraph("Cloud object storage for persistent food photos.", styles['TableCell']), Paragraph("<font color='#64748b'>Planned Expansion</font>", styles['TableCellBold'])],
    ]
    story.append(make_styled_table(integrations_data, [125, 110, 195, 110]))

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 13: APPLICATION WORKFLOWS AND STATE MACHINES
    # =========================================================================
    story.append(Paragraph("Chapter 13: Application Workflows & State Machine Architecture", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=10))

    story.append(Paragraph("13.1 Comprehensive Food Rescue Lifecycle", styles['SectionHeading']))
    story.append(Paragraph(
        "A food rescue mission moves through a strict 5-stage finite state machine governing data transitions across all four portals:<br/>"
        "$$\\mathbf{POSTED} \\longrightarrow \\mathbf{MATCHED} \\longrightarrow \\mathbf{ASSIGNED} \\longrightarrow \\mathbf{PICKED\\_UP} \\longrightarrow \\mathbf{DELIVERED}$$"
        "1. <b>POSTED:</b> Donor submits food item with photo and thermal storage conditions. AI calculates category suggestion and kinetic freshness score.<br/>"
        "2. <b>MATCHED:</b> An NGO claims the item via <code>POST /api/ngo/matches/{id}/accept</code>, binding the donation to that NGO.<br/>"
        "3. <b>ASSIGNED:</b> A volunteer accepts the dispatch alert via <code>POST /api/volunteer/accept</code>, initializing the two-leg navigation route.<br/>"
        "4. <b>PICKED_UP:</b> Courier arrives at donor premises, conducts physical sensory inspection, and advances stepper.<br/>"
        "5. <b>DELIVERED:</b> Courier reaches NGO shelter, hands over surplus food, and completes the mission, updating ESG metrics.",
        styles['AuditBody']
    ))
    story.append(Spacer(1, 10))

    # Embed State Machine Diagram
    state_diag_path = os.path.join(figures_dir, 'diagram_data_flow_state_machine.png')
    if os.path.exists(state_diag_path):
        story.append(Image(state_diag_path, width=PRINTABLE_WIDTH, height=PRINTABLE_WIDTH * 0.60))
        story.append(Paragraph("<i>Figure 13.1: ResQ Finite State Machine & Failover Execution Architecture.</i>", styles['Caption']))

    story.append(PageBreak())

    # =========================================================================
    # CHAPTER 14: TECHNOLOGY STACK AND DEPENDENCY ANALYSIS
    # =========================================================================
    story.append(Paragraph("Chapter 14: Technology Stack & Dependency Manifest Analysis", styles['ChapterHeading']))
    story.append(HRFlowable(width="100%", thickness=1, color=COLOR_PRIMARY, spaceBefore=2, spaceAfter=10))

    story.append(Paragraph("14.1 Production Dependency Manifests", styles['SectionHeading']))
    story.append(Paragraph(
        "A package-by-package dependency audit was conducted across <code>server/requirements.txt</code> and <code>food-rescue-frontend/package.json</code>:",
        styles['AuditBody']
    ))

    deps_data = [
        [Paragraph("<b>Package / Library</b>", styles['TableHeader']), Paragraph("<b>Ecosystem</b>", styles['TableHeader']), Paragraph("<b>Version</b>", styles['TableHeader']), Paragraph("<b>Architectural Responsibility</b>", styles['TableHeader'])],
        [Paragraph("<code>fastapi</code>", styles['TableCellBold']), Paragraph("Python", styles['TableCell']), Paragraph(">=0.110.0", styles['TableCell']), Paragraph("Asynchronous web framework & OpenAPI gateway.", styles['TableCell'])],
        [Paragraph("<code>uvicorn[standard]</code>", styles['TableCellBold']), Paragraph("Python", styles['TableCell']), Paragraph(">=0.28.0", styles['TableCell']), Paragraph("High-performance ASGI HTTP production server.", styles['TableCell'])],
        [Paragraph("<code>sqlalchemy</code>", styles['TableCellBold']), Paragraph("Python", styles['TableCell']), Paragraph(">=2.0.28", styles['TableCell']), Paragraph("Relational ORM & connection pool engine.", styles['TableCell'])],
        [Paragraph("<code>psycopg2-binary</code>", styles['TableCellBold']), Paragraph("Python", styles['TableCell']), Paragraph(">=2.9.9", styles['TableCell']), Paragraph("Native C-accelerated PostgreSQL database driver.", styles['TableCell'])],
        [Paragraph("<code>tensorflow</code>", styles['TableCellBold']), Paragraph("Python", styles['TableCell']), Paragraph("2.21.0", styles['TableCell']), Paragraph("Deep learning tensor runtime & Keras 3 engine.", styles['TableCell'])],
        [Paragraph("<code>protobuf</code>", styles['TableCellBold']), Paragraph("Python", styles['TableCell']), Paragraph("6.33.6", styles['TableCell']), Paragraph("Resolved Protobuf runtime gencode compatibility.", styles['TableCell'])],
        [Paragraph("<code>python-multipart</code>", styles['TableCellBold']), Paragraph("Python", styles['TableCell']), Paragraph("0.0.34", styles['TableCell']), Paragraph("Streaming multipart file upload parser for AI photos.", styles['TableCell'])],
        [Paragraph("<code>react</code> / <code>react-dom</code>", styles['TableCellBold']), Paragraph("Node.js", styles['TableCell']), Paragraph("19.2.8", styles['TableCell']), Paragraph("Declarative reactive UI component architecture.", styles['TableCell'])],
        [Paragraph("<code>vite</code>", styles['TableCellBold']), Paragraph("Node.js", styles['TableCell']), Paragraph("8.3.2", styles['TableCell']), Paragraph("Next-gen frontend build tool with Rolldown bundler.", styles['TableCell'])],
        [Paragraph("<code>tailwindcss</code>", styles['TableCellBold']), Paragraph("Node.js", styles['TableCell']), Paragraph("3.4.19", styles['TableCell']), Paragraph("Utility-first responsive design token system.", styles['TableCell'])],
        [Paragraph("<code>axios</code>", styles['TableCellBold']), Paragraph("Node.js", styles['TableCell']), Paragraph("1.20.0", styles['TableCell']), Paragraph("Promise-based HTTP client with timeout guards.", styles['TableCell'])],
        [Paragraph("<code>react-icons</code>", styles['TableCellBold']), Paragraph("Node.js", styles['TableCell']), Paragraph("5.7.0", styles['TableCell']), Paragraph("Comprehensive BoxIcons SVG iconography suite.", styles['TableCell'])],
    ]
    story.append(make_styled_table(deps_data, [130, 75, 75, 260]))

    return story

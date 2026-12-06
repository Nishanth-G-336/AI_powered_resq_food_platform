import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import os
from report_builder_helper import (
    FONT_FAMILY, apply_font, set_cell_margins, set_cell_background
)

def add_title_page(doc, mit_logo_path, anna_logo_path):
    # Paragraphs for Title Page
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(0)
    p_top.paragraph_format.space_after = Pt(8)
    
    # Add logos side by side in a 1-row, 2-col borderless table
    table_logo = doc.add_table(rows=1, cols=2)
    table_logo.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_left = table_logo.rows[0].cells[0]
    cell_right = table_logo.rows[0].cells[1]
    cell_left.width = Inches(3.0)
    cell_right.width = Inches(3.0)
    
    p_l = cell_left.paragraphs[0]
    p_l.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists(mit_logo_path):
        p_l.add_run().add_picture(mit_logo_path, width=Inches(1.25))
        
    p_r = cell_right.paragraphs[0]
    p_r.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists(anna_logo_path):
        p_r.add_run().add_picture(anna_logo_path, width=Inches(1.25))
        
    # Project Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(18)
    p_title.paragraph_format.space_after = Pt(12)
    p_title.paragraph_format.line_spacing = 1.25
    r_title = p_title.add_run("AI-POWERED FOOD RESCUE PLATFORM\n(ResQ Food)")
    apply_font(r_title, size_pt=16, bold=True)
    
    # Subtitle
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(6)
    p_sub.paragraph_format.space_after = Pt(14)
    r_sub = p_sub.add_run("PHASE I PROJECT REPORT")
    apply_font(r_sub, size_pt=14, bold=True)
    
    p_subby = doc.add_paragraph()
    p_subby.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_subby.paragraph_format.space_before = Pt(4)
    p_subby.paragraph_format.space_after = Pt(10)
    r_subby = p_subby.add_run("Submitted by")
    apply_font(r_subby, size_pt=12, italic=True)
    
    # Student details table
    tbl_stud = doc.add_table(rows=1, cols=2)
    tbl_stud.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_stud.rows[0].cells[0].width = Inches(2.5)
    tbl_stud.rows[0].cells[1].width = Inches(2.5)
    
    p_s1 = tbl_stud.rows[0].cells[0].paragraphs[0]
    p_s1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_s1 = p_s1.add_run("NIRANJAN S")
    apply_font(r_s1, size_pt=13, bold=True)
    
    p_s2 = tbl_stud.rows[0].cells[1].paragraphs[0]
    p_s2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_s2 = p_s2.add_run("611621104000")
    apply_font(r_s2, size_pt=13, bold=True)
    
    # Degree text
    p_deg = doc.add_paragraph()
    p_deg.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_deg.paragraph_format.space_before = Pt(16)
    p_deg.paragraph_format.space_after = Pt(4)
    r_deg1 = p_deg.add_run("in partial fulfillment for the award of the degree of\n")
    apply_font(r_deg1, size_pt=12, italic=True)
    r_deg2 = p_deg.add_run("BACHELOR OF ENGINEERING\nIN\nCOMPUTER SCIENCE AND ENGINEERING")
    apply_font(r_deg2, size_pt=13, bold=True)
    
    # Institution info
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(16)
    p_inst.paragraph_format.space_after = Pt(0)
    p_inst.paragraph_format.line_spacing = 1.2
    
    r_dept = p_inst.add_run("Department of Computer Science and Engineering\n")
    apply_font(r_dept, size_pt=12, bold=True)
    r_col = p_inst.add_run("MAHENDRA INSTITUTE OF TECHNOLOGY\n(Autonomous)\n")
    apply_font(r_col, size_pt=14, bold=True)
    r_loc = p_inst.add_run("Mahendhirapuri, Mallasamudram, Namakkal - 637503\n\nMAY 2026")
    apply_font(r_loc, size_pt=12, bold=True)
    
    doc.add_page_break()

def add_bonafide_certificate(doc):
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(0)
    p_inst.paragraph_format.space_after = Pt(2)
    p_inst.paragraph_format.line_spacing = 1.2
    
    r_col = p_inst.add_run("MAHENDRA INSTITUTE OF TECHNOLOGY\n(Autonomous)\n")
    apply_font(r_col, size_pt=14, bold=True)
    r_loc = p_inst.add_run("Mahendhirapuri, Mallasamudram, Namakkal - 637503\n")
    apply_font(r_loc, size_pt=12, bold=False)
    r_dept = p_inst.add_run("Department of Computer Science and Engineering\n")
    apply_font(r_dept, size_pt=12, bold=True)
    
    p_bon = doc.add_paragraph()
    p_bon.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_bon.paragraph_format.space_before = Pt(14)
    p_bon.paragraph_format.space_after = Pt(16)
    r_bon = p_bon.add_run("BONAFIDE CERTIFICATE")
    apply_font(r_bon, size_pt=14, bold=True)
    
    p_cert = doc.add_paragraph()
    p_cert.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_cert.paragraph_format.space_before = Pt(6)
    p_cert.paragraph_format.space_after = Pt(18)
    p_cert.paragraph_format.line_spacing = 1.5
    
    r_c1 = p_cert.add_run("Certified that this project report ")
    apply_font(r_c1, size_pt=12)
    r_c2 = p_cert.add_run("“AI-POWERED FOOD RESCUE PLATFORM (ResQ Food)”")
    apply_font(r_c2, size_pt=12, bold=True)
    r_c3 = p_cert.add_run(" is the bonafide work of ")
    apply_font(r_c3, size_pt=12)
    r_c4 = p_cert.add_run("“NIRANJAN S (611621104000)”")
    apply_font(r_c4, size_pt=12, bold=True)
    r_c5 = p_cert.add_run(" who carried out the project work under my supervision.")
    apply_font(r_c5, size_pt=12)
    
    # Signature table matching MIT layout
    tbl_sig = doc.add_table(rows=7, cols=2)
    tbl_sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_w = Inches(3.1)
    for row in tbl_sig.rows:
        row.cells[0].width = col_w
        row.cells[1].width = col_w
        
    labels = [
        ("SIGNATURE", "SIGNATURE"),
        ("Dr. [HOD Name], M.E., Ph.D.,", "[Supervisor Name], M.E., Ph.D.,"),
        ("HEAD OF THE DEPARTMENT", "SUPERVISOR"),
        ("Professor", "Assistant Professor"),
        ("Department of Computer Science and Engineering", "Department of Computer Science and Engineering"),
        ("Mahendra Institute of Technology (Autonomous)", "Mahendra Institute of Technology (Autonomous)"),
        ("Namakkal - 637503", "Namakkal - 637503")
    ]
    
    for r_idx, (c0_text, c1_text) in enumerate(labels):
        p0 = tbl_sig.rows[r_idx].cells[0].paragraphs[0]
        p1 = tbl_sig.rows[r_idx].cells[1].paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.space_before = Pt(1)
        p0.paragraph_format.space_after = Pt(1)
        p1.paragraph_format.space_before = Pt(1)
        p1.paragraph_format.space_after = Pt(1)
        
        is_bold = (r_idx in [0, 1, 2])
        r0 = p0.add_run(c0_text)
        apply_font(r0, size_pt=11, bold=is_bold)
        r1 = p1.add_run(c1_text)
        apply_font(r1, size_pt=11, bold=is_bold)
        
    doc.add_page_break()

def add_approval_certificate(doc):
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(0)
    p_inst.paragraph_format.space_after = Pt(2)
    p_inst.paragraph_format.line_spacing = 1.2
    
    r_col = p_inst.add_run("MAHENDRA INSTITUTE OF TECHNOLOGY\n(Autonomous)\n")
    apply_font(r_col, size_pt=14, bold=True)
    r_loc = p_inst.add_run("Mahendhirapuri, Mallasamudram, Namakkal - 637503\n")
    apply_font(r_loc, size_pt=12, bold=False)
    r_dept = p_inst.add_run("Department of Computer Science and Engineering\n")
    apply_font(r_dept, size_pt=12, bold=True)
    
    p_app = doc.add_paragraph()
    p_app.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_app.paragraph_format.space_before = Pt(14)
    p_app.paragraph_format.space_after = Pt(16)
    r_app = p_app.add_run("CERTIFICATE OF PROJECT APPROVAL")
    apply_font(r_app, size_pt=14, bold=True)
    
    p_cert = doc.add_paragraph()
    p_cert.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_cert.paragraph_format.space_before = Pt(6)
    p_cert.paragraph_format.space_after = Pt(24)
    p_cert.paragraph_format.line_spacing = 1.5
    
    r_a1 = p_cert.add_run("This is to certify that the Project report titled ")
    apply_font(r_a1, size_pt=12)
    r_a2 = p_cert.add_run("“AI-POWERED FOOD RESCUE PLATFORM (ResQ Food)”")
    apply_font(r_a2, size_pt=12, bold=True)
    r_a3 = p_cert.add_run(" is the approved record of work done by ")
    apply_font(r_a3, size_pt=12)
    r_a4 = p_cert.add_run("NIRANJAN S (611621104000)")
    apply_font(r_a4, size_pt=12, bold=True)
    r_a5 = p_cert.add_run(" in partial fulfillment for the award of the Degree of Bachelor of Engineering in Computer Science and Engineering during the academic year 2026-2027.")
    apply_font(r_a5, size_pt=12)
    
    # Signatures
    tbl_sup = doc.add_table(rows=2, cols=2)
    tbl_sup.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_sup.rows[0].cells[0].width = Inches(3.1)
    tbl_sup.rows[0].cells[1].width = Inches(3.1)
    
    p_s0 = tbl_sup.rows[0].cells[0].paragraphs[0]
    p_s0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_s0 = p_s0.add_run("SUPERVISOR\n(Signature with seal)")
    apply_font(r_s0, size_pt=11, bold=True)
    
    p_s1 = tbl_sup.rows[0].cells[1].paragraphs[0]
    p_s1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_s1 = p_s1.add_run("HEAD OF THE DEPARTMENT\n(Signature with seal)")
    apply_font(r_s1, size_pt=11, bold=True)
    
    p_date = doc.add_paragraph()
    p_date.paragraph_format.space_before = Pt(18)
    p_date.paragraph_format.space_after = Pt(14)
    r_date = p_date.add_run("Date: ____________________\t\t\tPlace: Mallasamudram")
    apply_font(r_date, size_pt=11)
    
    p_viva = doc.add_paragraph()
    p_viva.paragraph_format.space_before = Pt(14)
    p_viva.paragraph_format.space_after = Pt(20)
    r_viva = p_viva.add_run("Submitted for the end semester viva voce examination held on ____________________")
    apply_font(r_viva, size_pt=11)
    
    tbl_exam = doc.add_table(rows=1, cols=2)
    tbl_exam.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_exam.rows[0].cells[0].width = Inches(3.1)
    tbl_exam.rows[0].cells[1].width = Inches(3.1)
    
    p_e0 = tbl_exam.rows[0].cells[0].paragraphs[0]
    p_e0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_e0 = p_e0.add_run("INTERNAL EXAMINER")
    apply_font(r_e0, size_pt=11, bold=True)
    
    p_e1 = tbl_exam.rows[0].cells[1].paragraphs[0]
    p_e1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_e1 = p_e1.add_run("EXTERNAL EXAMINER")
    apply_font(r_e1, size_pt=11, bold=True)
    
    doc.add_page_break()

def add_acknowledgement(doc):
    p_ack = doc.add_paragraph()
    p_ack.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ack.paragraph_format.space_before = Pt(0)
    p_ack.paragraph_format.space_after = Pt(14)
    r_ack = p_ack.add_run("ACKNOWLEDGEMENT")
    apply_font(r_ack, size_pt=14, bold=True)
    
    paras = [
        "First and foremost, I express my profound gratitude to the Almighty for bestowing upon me the strength, wisdom, and perseverance to complete this Phase I project work successfully.",
        "I express my deepest sense of gratitude and respectful thanks to our respected Chairman, Vice Chairman, and Principal of Mahendra Institute of Technology (Autonomous), for providing state-of-the-art infrastructural facilities, advanced computational laboratories, and an inspiring academic atmosphere that encouraged me to pursue innovative engineering research.",
        "I record my heartfelt thanks and deep indebtedness to Dr. [HOD Name], M.E., Ph.D., Head of the Department of Computer Science and Engineering, for their valuable counsel, continuous encouragement, and scholarly guidance throughout the development of this project.",
        "I express my profound gratitude and sincere appreciation to my project supervisor, [Supervisor Name], M.E., Ph.D., Assistant Professor, Department of Computer Science and Engineering, for their exceptional guidance, critical insights, unwavering support, and meticulous suggestions that substantially enriched the quality and academic rigor of this report.",
        "I also extend my heartfelt thanks to all the faculty members and technical staff of the Department of Computer Science and Engineering for their generous cooperation, intellectual support, and guidance.",
        "Finally, I express my heartfelt gratitude to my beloved parents, family members, and friends for their endless moral support, patience, and constant encouragement throughout my academic journey."
    ]
    
    for t in paras:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.5
        r = p.add_run(t)
        apply_font(r, size_pt=12)
        
    p_name = doc.add_paragraph()
    p_name.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_name.paragraph_format.space_before = Pt(20)
    r_name = p_name.add_run("NIRANJAN S\n(611621104000)")
    apply_font(r_name, size_pt=12, bold=True)
    
    doc.add_page_break()

def add_abstract(doc):
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abs.paragraph_format.space_before = Pt(0)
    p_abs.paragraph_format.space_after = Pt(14)
    r_abs = p_abs.add_run("ABSTRACT")
    apply_font(r_abs, size_pt=14, bold=True)
    
    abs_text = [
        "Global food wastage represents a catastrophic paradox in modern supply chain management, wherein millions of tonnes of wholesome, edible surplus food are discarded daily into municipal landfills while significant urban populations experience acute nutritional vulnerability. Traditional redistribution paradigms remain predominantly manual, relying on sporadic phone calls, uncoordinated volunteer groups, and delayed logistics, resulting in spoilage of perishable cooked meals prior to collection. This project presents ResQ Food, an enterprise-grade, AI-powered food rescue and redistribution network engineered to optimize hyper-local surplus food allocation through automated computer vision categorization, empirical shelf-life decay modeling, and dynamic multi-tier geospatial dispatch.",
        "The technical architecture comprises a high-performance backend developed in FastAPI with 33 RESTful API endpoints, a responsive React 19 single-page web interface structured with role-specific dashboards, and a robust PostgreSQL 18 relational database supporting complete transaction atomicity. An 18-class MobileNetV2 deep learning classifier, pre-trained on ImageNet and fine-tuned on 9,580 annotated regional and continental food images, is incorporated to automatically predict food categories from donor-uploaded photographs with a verified test accuracy of 83.19% across 958 held-out test samples. To address critical microbial decay kinetics, a mathematical freshness attenuation engine calculates real-time shelf-life degradation as a function of elapsed preparation time and thermal storage conditions (ambient room temperature vs. refrigerated cold storage).",
        "Geographic routing is governed by an automated multi-tier Haversine dispatch algorithm that broadcasts surplus availability within an initial 5 km hyper-local radius, dynamically escalating to 15 km and 25 km emergency regional tiers if donations remain unclaimed as critical expiration thresholds approach. An integrated nearest-neighbor heuristic matches vetted volunteer couriers and renders live waypoint navigation via Leaflet OpenStreetMap cartography. Security is enforced through JSON Web Token (JWT) cryptographic signatures and fine-grained Role-Based Access Control (RBAC) across four operational portals: Food Donor, NGO Operations, Volunteer Courier, and System Administration HQ.",
        "Phase I implementation outcomes validate end-to-end operational readiness across all four portals, sub-second API latencies (<120 ms), deterministic state machine transitions with safe cancellation rollback safeguards, and resilient database integrity. The developed platform successfully establishes an academically rigorous and technologically viable foundation for Phase II field trials, automated IoT cold-chain sensor integration, and large-scale metropolitan deployment."
    ]
    
    for t in abs_text:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.5
        r = p.add_run(t)
        apply_font(r, size_pt=12)
        
    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_before = Pt(6)
    p_kw.paragraph_format.space_after = Pt(0)
    p_kw.paragraph_format.line_spacing = 1.5
    r_kwh = p_kw.add_run("Keywords: ")
    apply_font(r_kwh, size_pt=12, bold=True)
    r_kwt = p_kw.add_run("Food Rescue Platform, MobileNetV2 Deep Learning, Shelf-Life Decay Kinetics, Multi-Tier Haversine Dispatch, Role-Based Access Control, FastAPI, React 19, PostgreSQL 18.")
    apply_font(r_kwt, size_pt=12, italic=True)
    
    doc.add_page_break()

def add_table_of_contents(doc):
    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc.paragraph_format.space_before = Pt(0)
    p_toc.paragraph_format.space_after = Pt(14)
    r_toc = p_toc.add_run("TABLE OF CONTENTS")
    apply_font(r_toc, size_pt=14, bold=True)
    
    toc_data = [
        ("", "ABSTRACT", "v"),
        ("", "LIST OF TABLES", "ix"),
        ("", "LIST OF FIGURES", "x"),
        ("", "LIST OF SYMBOLS AND ABBREVIATIONS", "xi"),
        ("1", "INTRODUCTION", "13"),
        ("1.1", "Project Background and Societal Context", "13"),
        ("1.2", "Problem Statement and Core Vulnerabilities", "14"),
        ("1.3", "Aim and Key Objectives", "14"),
        ("1.4", "Project Scope and Delimitations", "15"),
        ("1.5", "Key Features and Technical Contributions", "15"),
        ("1.6", "Organization of the Project Report", "16"),
        ("2", "SYSTEM ANALYSIS", "17"),
        ("2.1", "Existing Food Redistribution Paradigms", "17"),
        ("2.2", "Limitations and Vulnerabilities of Existing Systems", "17"),
        ("2.3", "Proposed ResQ Food Platform", "18"),
        ("2.4", "Key Advantages of the Proposed Architecture", "18"),
        ("2.5", "System Actors and Role Responsibilities", "19"),
        ("2.6", "Feasibility Study (Technical, Operational, Economic)", "19"),
        ("2.7", "System Constraints and Operational Assumptions", "20"),
        ("3", "LITERATURE SURVEY", "21"),
        ("3.1", "Scope, Objectives, and Survey Methodology", "21"),
        ("3.2", "Review of Modern Food Redistribution Platforms", "21"),
        ("3.3", "Computer Vision and Deep Learning in Food Recognition", "21"),
        ("3.4", "Dynamic Logistics, Vehicle Routing, and Matching Algorithms", "22"),
        ("3.5", "Perishability, Shelf-Life Decay, and Food Safety Standards", "22"),
        ("3.6", "Comparative Analysis of Related Systems", "22"),
        ("3.7", "Research Gap Identification and Project Positioning", "23"),
        ("4", "SYSTEM REQUIREMENTS SPECIFICATION", "24"),
        ("4.1", "User Classes and System Stakeholders", "24"),
        ("4.2", "Functional Requirements Specification", "24"),
        ("4.3", "Non-Functional Requirements Specification", "25"),
        ("4.4", "Hardware and Software Environment Specifications", "25"),
        ("4.5", "External Interface and Integration Requirements", "26"),
        ("5", "SYSTEM DESIGN", "27"),
        ("5.1", "High-Level Architectural Design", "27"),
        ("5.2", "Data Flow and Donation State Transition Model", "28"),
        ("5.3", "Dynamic Multi-Tier Radius Expansion and Dispatch Logistics", "29"),
        ("5.4", "Deep Learning Classification Pipeline Design", "30"),
        ("5.5", "Relational Database Schema and Entity-Relationship Model", "31"),
        ("6", "IMPLEMENTATION DETAILS", "33"),
        ("6.1", "Frontend Architecture and Component Engineering (React 19)", "33"),
        ("6.2", "Backend API Development and Endpoint Engineering (FastAPI)", "33"),
        ("6.3", "Relational Database Persistence Layer (PostgreSQL 18)", "35"),
        ("6.4", "MobileNetV2 18-Class Classifier Training and Integration", "35"),
        ("6.5", "Mathematical Shelf-Life Decay Formulation", "37"),
        ("6.6", "Dynamic Haversine Multi-Tier Dispatch Logic", "37"),
        ("6.7", "Donor Cancellation Workflow and Automated Rollback Rerouting", "38"),
        ("7", "SYSTEM TESTING AND VERIFICATION", "39"),
        ("7.1", "Testing Strategy and Verification Framework", "39"),
        ("7.2", "Unit and Component Testing", "39"),
        ("7.3", "End-to-End Workflow and Integration Testing", "39"),
        ("7.4", "Security, Authorization, and Role-Boundary Testing", "39"),
        ("7.5", "Comprehensive Test Execution Matrix and Observed Results", "40"),
        ("8", "RESULTS AND DISCUSSION", "42"),
        ("8.1", "Live Application Module Verification and User Interface Analysis", "42"),
        ("8.2", "MobileNetV2 18-Class Classifier Performance Evaluation", "50"),
        ("8.3", "Geospatial Dispatch Latency and Radius Expansion Benchmarks", "51"),
        ("8.4", "System Limitations and Critical Operational Discussion", "51"),
        ("9", "CONCLUSION AND FUTURE WORK", "52"),
        ("9.1", "Phase I Technical Achievements and Summary of Deliverables", "52"),
        ("9.2", "Academic and Practical Contributions", "53"),
        ("9.3", "Identified Limitations and Field Constraints", "53"),
        ("9.4", "Phase II Future Research and Development Roadmap", "53"),
        ("", "REFERENCES", "54"),
        ("", "APPENDIX A: COMPLETE REST API ENDPOINT SPECIFICATION", "56"),
        ("", "APPENDIX B: POSTGRESQL RELATIONAL DATABASE SCHEMA DDL", "59")
    ]
    
    # Render TOC as structured table matching MIT format
    tbl = doc.add_table(rows=len(toc_data) + 1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.rows[0].cells[0].width = Inches(1.1)
    tbl.rows[0].cells[1].width = Inches(4.5)
    tbl.rows[0].cells[2].width = Inches(0.8)
    
    # Header
    h0 = tbl.rows[0].cells[0].paragraphs[0]
    h1 = tbl.rows[0].cells[1].paragraphs[0]
    h2 = tbl.rows[0].cells[2].paragraphs[0]
    h0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    set_cell_background(tbl.rows[0].cells[0], "EAEEF3")
    set_cell_background(tbl.rows[0].cells[1], "EAEEF3")
    set_cell_background(tbl.rows[0].cells[2], "EAEEF3")
    
    rh0 = h0.add_run("CHAPTER NO.")
    rh1 = h1.add_run("TITLE")
    rh2 = h2.add_run("PAGE NO.")
    apply_font(rh0, size_pt=10.5, bold=True)
    apply_font(rh1, size_pt=10.5, bold=True)
    apply_font(rh2, size_pt=10.5, bold=True)
    
    for idx, (num, title, page) in enumerate(toc_data):
        row = tbl.rows[idx + 1]
        c0, c1, c2 = row.cells[0], row.cells[1], row.cells[2]
        c0.width = Inches(1.1)
        c1.width = Inches(4.5)
        c2.width = Inches(0.8)
        
        p0, p1, p2 = c0.paragraphs[0], c1.paragraphs[0], c2.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(0)
        p0.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.line_spacing = 1.15
        p2.paragraph_format.line_spacing = 1.15
        
        set_cell_margins(c0, top=40, bottom=40, left=60, right=60)
        set_cell_margins(c1, top=40, bottom=40, left=80, right=80)
        set_cell_margins(c2, top=40, bottom=40, left=60, right=60)
        
        is_major = (num.isdigit() or num == "" and title in ["ABSTRACT", "LIST OF TABLES", "LIST OF FIGURES", "LIST OF SYMBOLS AND ABBREVIATIONS", "REFERENCES", "APPENDIX A: COMPLETE REST API ENDPOINT SPECIFICATION", "APPENDIX B: POSTGRESQL RELATIONAL DATABASE SCHEMA DDL"])
        
        r0 = p0.add_run(num)
        apply_font(r0, size_pt=10, bold=is_major)
        
        indent = "    " if "." in num else ""
        r1 = p1.add_run(indent + title)
        apply_font(r1, size_pt=10, bold=is_major)
        
        r2 = p2.add_run(page)
        apply_font(r2, size_pt=10, bold=is_major)
        
    doc.add_page_break()

def add_list_of_tables(doc):
    p_lot = doc.add_paragraph()
    p_lot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lot.paragraph_format.space_before = Pt(0)
    p_lot.paragraph_format.space_after = Pt(14)
    r_lot = p_lot.add_run("LIST OF TABLES")
    apply_font(r_lot, size_pt=14, bold=True)
    
    tables_meta = [
        ("Table 3.1", "Comparative Analysis of Modern Food Redistribution Platforms and AI Systems", "22"),
        ("Table 4.1", "Functional Requirements Specification Categorized by Stakeholder Role", "24"),
        ("Table 4.2", "Hardware, Software, and Network Infrastructure Specifications", "25"),
        ("Table 5.1", "PostgreSQL Relational Schema Definitions, Constraints, and Relationships", "31"),
        ("Table 6.1", "FastAPI RESTful API Endpoint Inventory (33 Modular Routes)", "33"),
        ("Table 6.2", "18-Class Food Categorization Taxonomy, Baseline Perishability, and Thermal Multipliers", "36"),
        ("Table 7.1", "Comprehensive System Test Execution Matrix, Verification Cases, and Outcomes", "40"),
        ("Table 8.1", "MobileNetV2 18-Class Classifier Evaluation Metrics on Test Split (958 Images)", "50"),
        ("Table 8.2", "Dynamic Multi-Tier Haversine Radius Expansion Latency and Notification Benchmarks", "51")
    ]
    
    tbl = doc.add_table(rows=len(tables_meta) + 1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.rows[0].cells[0].width = Inches(1.2)
    tbl.rows[0].cells[1].width = Inches(4.4)
    tbl.rows[0].cells[2].width = Inches(0.8)
    
    set_cell_background(tbl.rows[0].cells[0], "EAEEF3")
    set_cell_background(tbl.rows[0].cells[1], "EAEEF3")
    set_cell_background(tbl.rows[0].cells[2], "EAEEF3")
    
    h0 = tbl.rows[0].cells[0].paragraphs[0]
    h1 = tbl.rows[0].cells[1].paragraphs[0]
    h2 = tbl.rows[0].cells[2].paragraphs[0]
    h0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    apply_font(h0.add_run("TABLE NO."), size_pt=10.5, bold=True)
    apply_font(h1.add_run("TITLE"), size_pt=10.5, bold=True)
    apply_font(h2.add_run("PAGE NO."), size_pt=10.5, bold=True)
    
    for idx, (tnum, title, page) in enumerate(tables_meta):
        row = tbl.rows[idx + 1]
        c0, c1, c2 = row.cells[0], row.cells[1], row.cells[2]
        c0.width = Inches(1.2)
        c1.width = Inches(4.4)
        c2.width = Inches(0.8)
        
        p0, p1, p2 = c0.paragraphs[0], c1.paragraphs[0], c2.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        set_cell_margins(c0, top=50, bottom=50, left=60, right=60)
        set_cell_margins(c1, top=50, bottom=50, left=80, right=80)
        set_cell_margins(c2, top=50, bottom=50, left=60, right=60)
        
        apply_font(p0.add_run(tnum), size_pt=10, bold=True)
        apply_font(p1.add_run(title), size_pt=10)
        apply_font(p2.add_run(page), size_pt=10)
        
    doc.add_page_break()

def add_list_of_figures(doc):
    p_lof = doc.add_paragraph()
    p_lof.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lof.paragraph_format.space_before = Pt(0)
    p_lof.paragraph_format.space_after = Pt(14)
    r_lof = p_lof.add_run("LIST OF FIGURES")
    apply_font(r_lof, size_pt=14, bold=True)
    
    figures_meta = [
        ("Fig 5.1", "High-Level System Architecture of ResQ Food Platform", "27"),
        ("Fig 5.2", "End-to-End Data Flow and Donation State Transition Model", "28"),
        ("Fig 5.3", "Dynamic Multi-Tier Radius Expansion and Nearest-Neighbor Logistics Model", "29"),
        ("Fig 5.4", "MobileNetV2 Deep Learning Inference and Classification Pipeline", "30"),
        ("Fig 5.5", "Relational Database Entity-Relationship Diagram (ERD)", "31"),
        ("Fig 8.1", "Unified Authentication Gateways: (a) Sign-In and (b) Account Registration", "42"),
        ("Fig 8.2", "Food Donor Operations Dashboard and Real-Time Donation Metrics", "43"),
        ("Fig 8.3", "Food Donation Intake Interface with Thermal Freshness Calibration and AI Suggestion", "43"),
        ("Fig 8.4", "Donor Donation Management and Historical Audit Log", "44"),
        ("Fig 8.5", "NGO Operations Center and Real-Time Triage Queue", "45"),
        ("Fig 8.6", "NGO Matched Donations Interface with Multi-Tier Dynamic Radius Indicators", "45"),
        ("Fig 8.7", "NGO Historical Food Receipts and Compliance Records", "46"),
        ("Fig 8.8", "Volunteer Courier Operations Dashboard and Task Queue", "47"),
        ("Fig 8.9", "Volunteer Active Rescue Navigation with Live OpenStreetMap/Leaflet Cartography", "47"),
        ("Fig 8.10", "Volunteer Completed Deliveries and Performance Records", "48"),
        ("Fig 8.11", "System Administrative HQ Dashboard and Network-Wide Key Performance Indicators", "49"),
        ("Fig 8.12", "System Infrastructure Health, Latency Metrics, and Database Oversight", "49")
    ]
    
    tbl = doc.add_table(rows=len(figures_meta) + 1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.rows[0].cells[0].width = Inches(1.2)
    tbl.rows[0].cells[1].width = Inches(4.4)
    tbl.rows[0].cells[2].width = Inches(0.8)
    
    set_cell_background(tbl.rows[0].cells[0], "EAEEF3")
    set_cell_background(tbl.rows[0].cells[1], "EAEEF3")
    set_cell_background(tbl.rows[0].cells[2], "EAEEF3")
    
    h0 = tbl.rows[0].cells[0].paragraphs[0]
    h1 = tbl.rows[0].cells[1].paragraphs[0]
    h2 = tbl.rows[0].cells[2].paragraphs[0]
    h0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    apply_font(h0.add_run("FIGURE NO."), size_pt=10.5, bold=True)
    apply_font(h1.add_run("TITLE"), size_pt=10.5, bold=True)
    apply_font(h2.add_run("PAGE NO."), size_pt=10.5, bold=True)
    
    for idx, (fnum, title, page) in enumerate(figures_meta):
        row = tbl.rows[idx + 1]
        c0, c1, c2 = row.cells[0], row.cells[1], row.cells[2]
        c0.width = Inches(1.2)
        c1.width = Inches(4.4)
        c2.width = Inches(0.8)
        
        p0, p1, p2 = c0.paragraphs[0], c1.paragraphs[0], c2.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        set_cell_margins(c0, top=50, bottom=50, left=60, right=60)
        set_cell_margins(c1, top=50, bottom=50, left=80, right=80)
        set_cell_margins(c2, top=50, bottom=50, left=60, right=60)
        
        apply_font(p0.add_run(fnum), size_pt=10, bold=True)
        apply_font(p1.add_run(title), size_pt=10)
        apply_font(p2.add_run(page), size_pt=10)
        
    doc.add_page_break()

def add_list_of_symbols_abbreviations(doc):
    p_loa = doc.add_paragraph()
    p_loa.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_loa.paragraph_format.space_before = Pt(0)
    p_loa.paragraph_format.space_after = Pt(14)
    r_loa = p_loa.add_run("LIST OF SYMBOLS AND ABBREVIATIONS")
    apply_font(r_loa, size_pt=14, bold=True)
    
    abbreviations = [
        ("AI", "Artificial Intelligence"),
        ("API", "Application Programming Interface"),
        ("CNN", "Convolutional Neural Network"),
        ("CORS", "Cross-Origin Resource Sharing"),
        ("CRUD", "Create, Read, Update, Delete"),
        ("CSV", "Comma-Separated Values"),
        ("DDL", "Data Definition Language"),
        ("DFD", "Data Flow Diagram"),
        ("DL", "Deep Learning"),
        ("ERD", "Entity-Relationship Diagram"),
        ("ETA", "Estimated Time of Arrival"),
        ("FSSAI", "Food Safety and Standards Authority of India"),
        ("GPS", "Global Positioning System"),
        ("GPU", "Graphics Processing Unit"),
        ("HTTP", "Hypertext Transfer Protocol"),
        ("HTTPS", "Hypertext Transfer Protocol Secure"),
        ("IEEE", "Institute of Electrical and Electronics Engineers"),
        ("IoT", "Internet of Things"),
        ("JSON", "JavaScript Object Notation"),
        ("JWT", "JSON Web Token"),
        ("KPI", "Key Performance Indicator"),
        ("ML", "Machine Learning"),
        ("NGO", "Non-Governmental Organization"),
        ("ORM", "Object-Relational Mapping"),
        ("OSM", "OpenStreetMap"),
        ("RBAC", "Role-Based Access Control"),
        ("REST", "Representational State Transfer"),
        ("RGB", "Red Green Blue (Color Model)"),
        ("SGD", "Stochastic Gradient Descent"),
        ("SPA", "Single Page Application"),
        ("SQL", "Structured Query Language"),
        ("UI", "User Interface"),
        ("UML", "Unified Modeling Language"),
        ("URI", "Uniform Resource Identifier"),
        ("URL", "Uniform Resource Locator"),
        ("UUID", "Universally Unique Identifier"),
        ("VRP", "Vehicle Routing Problem"),
        ("WHO", "World Health Organization")
    ]
    
    tbl = doc.add_table(rows=len(abbreviations) + 1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.rows[0].cells[0].width = Inches(1.8)
    tbl.rows[0].cells[1].width = Inches(4.6)
    
    set_cell_background(tbl.rows[0].cells[0], "EAEEF3")
    set_cell_background(tbl.rows[0].cells[1], "EAEEF3")
    
    h0 = tbl.rows[0].cells[0].paragraphs[0]
    h1 = tbl.rows[0].cells[1].paragraphs[0]
    h0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    apply_font(h0.add_run("ABBREVIATION"), size_pt=10.5, bold=True)
    apply_font(h1.add_run("EXPANSION / DESCRIPTION"), size_pt=10.5, bold=True)
    
    for idx, (abbr, desc) in enumerate(abbreviations):
        row = tbl.rows[idx + 1]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Inches(1.8)
        c1.width = Inches(4.6)
        
        p0, p1 = c0.paragraphs[0], c1.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        
        set_cell_margins(c0, top=40, bottom=40, left=60, right=60)
        set_cell_margins(c1, top=40, bottom=40, left=80, right=80)
        
        apply_font(p0.add_run(abbr), size_pt=10, bold=True)
        apply_font(p1.add_run(desc), size_pt=10)
        
    doc.add_page_break()

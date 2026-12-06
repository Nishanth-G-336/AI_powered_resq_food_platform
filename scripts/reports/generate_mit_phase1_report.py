import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from report_builder_helper import FONT_FAMILY
from report_content_prelim import (
    add_title_page, add_bonafide_certificate, add_approval_certificate,
    add_acknowledgement, add_abstract, add_table_of_contents,
    add_list_of_tables, add_list_of_figures, add_list_of_symbols_abbreviations
)
from report_content_ch1_to_5 import (
    build_chapter_1, build_chapter_2, build_chapter_3, build_chapter_4, build_chapter_5
)
from report_content_ch6_to_9 import (
    build_chapter_6, build_chapter_7, build_chapter_8, build_chapter_9,
    build_references, build_appendices
)

def add_page_number_field(run):
    fldSimple = parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="PAGE"/>')
    run._r.append(fldSimple)

def setup_page_numbering(doc):
    for s_idx, section in enumerate(doc.sections):
        footer = section.footer
        p_ft = footer.paragraphs[0]
        p_ft.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_ft.text = ""
        r_num = p_ft.add_run()
        r_num.font.name = FONT_FAMILY
        r_num.font.size = Pt(10)
        add_page_number_field(r_num)

def set_document_defaults(doc):
    # Set page size to A4
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    
    # Official MIT Margins: Left 1.25 in (binding), Right 1.0 in, Top 1.0 in, Bottom 1.0 in
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.0)
    
    # Set default style font to Times New Roman
    style = doc.styles['Normal']
    font = style.font
    font.name = FONT_FAMILY
    font.size = Pt(12)
    font.color.rgb = RGBColor(0, 0, 0)
    
    # Normal paragraph format
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_before = Pt(0)
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

def generate_report():
    print("=" * 60)
    print("RESQ FOOD: PHASE I PROJECT REPORT GENERATOR")
    print("Guidelines: Mahendra Institute of Technology (Autonomous)")
    print("=" * 60)
    
    doc = docx.Document()
    set_document_defaults(doc)
    
    # Asset paths
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    mit_logo = os.path.join(base_dir, "assets", "logos", "image1.png")
    anna_logo = os.path.join(base_dir, "assets", "logos", "image2.png")
    figures_dir = os.path.join(base_dir, "assets", "diagrams")
    screenshots_dir = os.path.join(base_dir, "assets", "screenshots")
    output_docx = os.path.join(base_dir, "docs", "reports", "ResQ_Food_Phase_I_Project_Report.docx")
    
    # 1. Preliminary Pages
    print("Generating Preliminary Pages...")
    print("  -> Title / Cover Page")
    add_title_page(doc, mit_logo, anna_logo)
    
    print("  -> Bonafide Certificate")
    add_bonafide_certificate(doc)
    
    print("  -> Certificate of Project Approval")
    add_approval_certificate(doc)
    
    print("  -> Acknowledgement")
    add_acknowledgement(doc)
    
    print("  -> Abstract")
    add_abstract(doc)
    
    print("  -> Table of Contents")
    add_table_of_contents(doc)
    
    print("  -> List of Tables")
    add_list_of_tables(doc)
    
    print("  -> List of Figures")
    add_list_of_figures(doc)
    
    print("  -> List of Symbols and Abbreviations")
    add_list_of_symbols_abbreviations(doc)
    
    # 2. Main Body Chapters
    print("Generating Chapter 1: Introduction...")
    build_chapter_1(doc)
    
    print("Generating Chapter 2: System Analysis...")
    build_chapter_2(doc)
    
    print("Generating Chapter 3: Literature Survey...")
    build_chapter_3(doc)
    
    print("Generating Chapter 4: System Requirements Specification...")
    build_chapter_4(doc)
    
    print("Generating Chapter 5: System Design (Architecture, DFD, ERD, AI)...")
    build_chapter_5(doc, figures_dir)
    
    print("Generating Chapter 6: Implementation Details (FastAPI, React 19, MobileNetV2)...")
    build_chapter_6(doc)
    
    print("Generating Chapter 7: System Testing and Verification...")
    build_chapter_7(doc)
    
    print("Generating Chapter 8: Results and Discussion (Screenshots & Evaluation)...")
    build_chapter_8(doc, screenshots_dir)
    
    print("Generating Chapter 9: Conclusion and Future Work...")
    build_chapter_9(doc)
    
    # 3. References and Appendices
    print("Generating References (Harvard/IEEE format)...")
    build_references(doc)
    
    print("Generating Appendices (API Inventory & Database Schema)...")
    build_appendices(doc)
    
    # Setup page numbers in footer
    setup_page_numbering(doc)
    
    print(f"Saving finalized document to: {output_docx}...")
    doc.save(output_docx)
    print("DOCUMENT GENERATED SUCCESSFULLY!")
    
    # Report basic statistics
    file_size_mb = os.path.getsize(output_docx) / (1024 * 1024)
    print(f"File size: {file_size_mb:.2f} MB")
    print(f"Paragraphs: {len(doc.paragraphs)}")
    print(f"Tables: {len(doc.tables)}")

if __name__ == "__main__":
    generate_report()

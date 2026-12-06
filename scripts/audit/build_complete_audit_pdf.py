# -*- coding: utf-8 -*-
"""
build_complete_audit_pdf.py - Master PDF Assembly and Compilation Script.
Generates: Complete_Project_Technical_Audit_and_Documentation.pdf
"""

import os
import sys
from reportlab.platypus import SimpleDocTemplate
from reportlab.lib.pagesizes import letter

# Ensure local audit_artifacts directory is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pdf_styles import (
    NumberedCanvas, get_audit_styles,
    PAGE_WIDTH, PAGE_HEIGHT, LEFT_MARGIN, RIGHT_MARGIN, TOP_MARGIN, BOTTOM_MARGIN
)
from pdf_chapters_1_to_7 import build_front_matter_and_ch1_to_7
from pdf_chapters_8_to_14 import build_chapters_8_to_14
from pdf_chapters_15_to_20 import build_chapters_15_to_20

def main():
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    output_pdf_path = os.path.join(root_dir, 'docs', 'reports', 'Complete_Project_Technical_Audit_and_Documentation.pdf')
    figures_dir = os.path.join(root_dir, 'assets', 'diagrams')

    print(f"Target PDF Output: {output_pdf_path}")
    print(f"Figures Directory: {figures_dir}")

    # Initialize Document Template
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

    print("Building Front Matter & Chapters 1 - 7...")
    story.extend(build_front_matter_and_ch1_to_7(styles, figures_dir))

    print("Building Chapters 8 - 14 (including Deep Learning AI Colab Model)...")
    story.extend(build_chapters_8_to_14(styles, figures_dir))

    print("Building Chapters 15 - 20 & Closing Appendices...")
    story.extend(build_chapters_15_to_20(styles, figures_dir))

    print(f"Compiling document story with {len(story)} flowable elements...")
    doc.build(story, canvasmaker=NumberedCanvas)

    if os.path.exists(output_pdf_path):
        size_bytes = os.path.getsize(output_pdf_path)
        print(f"SUCCESS: Generated {output_pdf_path} ({size_bytes} bytes, {size_bytes / 1024:.1f} KB)")
    else:
        print("ERROR: PDF file was not created!")
        sys.exit(1)

if __name__ == '__main__':
    main()


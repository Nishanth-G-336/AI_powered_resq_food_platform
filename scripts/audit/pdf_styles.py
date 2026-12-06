# -*- coding: utf-8 -*-
"""
pdf_styles.py - Visual styling, color palettes, and custom Flowable components
for the ResQ Technical Audit and Architectural Reference PDF.
"""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable, Image, Preformatted
)

# Page Geometry: Letter size = 612 x 792 pt
PAGE_WIDTH, PAGE_HEIGHT = letter
LEFT_MARGIN = 36
RIGHT_MARGIN = 36
TOP_MARGIN = 54
BOTTOM_MARGIN = 54
PRINTABLE_WIDTH = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN # 540 pt

# Color Palette: Executive Modern Slate & Emerald
COLOR_PRIMARY = colors.HexColor('#059669')      # Emerald Primary
COLOR_PRIMARY_DARK = colors.HexColor('#065f46') # Dark Emerald
COLOR_PRIMARY_LIGHT = colors.HexColor('#ecfdf5')# 50-tint Emerald
COLOR_SECONDARY = colors.HexColor('#0284c7')    # Ocean Blue
COLOR_NAVY = colors.HexColor('#0f172a')         # Deep Navy 900
COLOR_SLATE_DARK = colors.HexColor('#1e293b')   # Slate 800
COLOR_SLATE_MID = colors.HexColor('#475569')    # Slate 600
COLOR_SLATE_LIGHT = colors.HexColor('#f8fafc')  # Slate 50
COLOR_BORDER = colors.HexColor('#cbd5e1')       # Slate 300
COLOR_AMBER = colors.HexColor('#d97706')        # Warning Amber
COLOR_AMBER_LIGHT = colors.HexColor('#fffbeb')  # Amber 50
COLOR_RED = colors.HexColor('#dc2626')          # Critical Red
COLOR_RED_LIGHT = colors.HexColor('#fef2f2')    # Red 50
COLOR_PURPLE = colors.HexColor('#7c3aed')       # AI Purple
COLOR_PURPLE_LIGHT = colors.HexColor('#faf5ff') # Purple 50

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas that computes exact page count and renders
    running headers and footers dynamically.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        # Suppress header and footer on cover page (Page 1)
        if self._pageNumber > 1:
            self.saveState()
            self.setFont('Helvetica-Bold', 8)
            self.setFillColor(colors.HexColor('#64748b'))

            # Running Header
            self.drawString(LEFT_MARGIN, PAGE_HEIGHT - 38, 'ResQ PLATFORM - COMPREHENSIVE TECHNICAL AUDIT & ARCHITECTURAL REFERENCE')
            self.setFont('Helvetica', 8)
            self.drawRightString(PAGE_WIDTH - RIGHT_MARGIN, PAGE_HEIGHT - 38, 'CONFIDENTIAL')
            
            # Header Divider
            self.setStrokeColor(COLOR_BORDER)
            self.setLineWidth(0.6)
            self.line(LEFT_MARGIN, PAGE_HEIGHT - 44, PAGE_WIDTH - RIGHT_MARGIN, PAGE_HEIGHT - 44)

            # Running Footer Divider
            self.line(LEFT_MARGIN, 44, PAGE_WIDTH - RIGHT_MARGIN, 44)

            # Running Footer
            self.setFont('Helvetica', 8)
            self.drawString(LEFT_MARGIN, 32, 'Audited on: November 26, 2026 | ResQ Engineering & Architecture Audit')
            page_str = f'Page {self._pageNumber} of {total_pages}'
            self.drawRightString(PAGE_WIDTH - RIGHT_MARGIN, 32, page_str)
            self.restoreState()


def get_audit_styles():
    """Builds and returns custom typography and paragraph styles."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        'CoverSuper',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=COLOR_PRIMARY,
        alignment=TA_LEFT,
        spaceAfter=6
    ))

    styles.add(ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=32,
        textColor=COLOR_NAVY,
        alignment=TA_LEFT,
        spaceAfter=10
    ))

    styles.add(ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=13,
        leading=18,
        textColor=COLOR_SLATE_MID,
        alignment=TA_LEFT,
        spaceAfter=20
    ))

    styles.add(ParagraphStyle(
        'ChapterHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=COLOR_NAVY,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=COLOR_PRIMARY_DARK,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        'SubSectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=14,
        textColor=COLOR_SLATE_DARK,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        'AuditBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=COLOR_SLATE_DARK,
        spaceAfter=6,
        alignment=TA_JUSTIFY
    ))

    styles.add(ParagraphStyle(
        'AuditBodyBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=12,
        textColor=COLOR_NAVY,
        spaceAfter=6
    ))

    styles.add(ParagraphStyle(
        'BulletItem',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=COLOR_SLATE_DARK,
        leftIndent=14,
        firstLineIndent=-10,
        spaceAfter=3
    ))

    styles.add(ParagraphStyle(
        'CodeSnippet',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#38bdf8'),
        spaceAfter=0
    ))

    styles.add(ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.white,
        alignment=TA_LEFT
    ))

    styles.add(ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=10,
        textColor=COLOR_SLATE_DARK,
        alignment=TA_LEFT
    ))

    styles.add(ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=10,
        textColor=COLOR_NAVY,
        alignment=TA_LEFT
    ))

    styles.add(ParagraphStyle(
        'CalloutTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        spaceAfter=3
    ))

    styles.add(ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=COLOR_SLATE_DARK
    ))

    styles.add(ParagraphStyle(
        'DiagramCaption',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=11,
        textColor=COLOR_SLATE_MID,
        alignment=TA_CENTER,
        spaceAfter=10
    ))

    styles.add(ParagraphStyle(
        'Caption',
        parent=styles['DiagramCaption']
    ))

    return styles


def make_callout(styles, text, title="AUDIT FINDING", alert_type="info"):
    """Creates a beautifully styled, enclosed callout box."""
    if alert_type == "danger" or alert_type == "critical":
        bg = COLOR_RED_LIGHT
        border = COLOR_RED
        title_color = COLOR_RED
    elif alert_type == "warning":
        bg = COLOR_AMBER_LIGHT
        border = COLOR_AMBER
        title_color = COLOR_AMBER
    elif alert_type == "success":
        bg = COLOR_PRIMARY_LIGHT
        border = COLOR_PRIMARY
        title_color = COLOR_PRIMARY_DARK
    elif alert_type == "ai":
        bg = COLOR_PURPLE_LIGHT
        border = COLOR_PURPLE
        title_color = COLOR_PURPLE
    else:
        bg = COLOR_SLATE_LIGHT
        border = COLOR_SECONDARY
        title_color = COLOR_SECONDARY

    title_p = Paragraph(f"<font color='{border.hexval()}'><b>{title}</b></font>", styles['CalloutTitle'])
    body_p = Paragraph(text, styles['CalloutText'])

    data = [[title_p], [body_p]]
    t = Table(data, colWidths=[PRINTABLE_WIDTH])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('BOX', (0,0), (-1,-1), 1, border),
        ('LINEBEFORE', (0,0), (0,-1), 4, border),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    return t


def make_styled_table(data_rows, col_widths, is_header=True):
    """
    Renders an autowrapped, styled data table with alternating rows.
    data_rows: list of lists containing Paragraph or text elements.
    col_widths: list of column widths in points summing up to PRINTABLE_WIDTH (540pt).
    """
    t = Table(data_rows, colWidths=col_widths, repeatRows=1 if is_header else 0)
    ts = [
        ('BOX', (0,0), (-1,-1), 0.8, COLOR_BORDER),
        ('INNERGRID', (0,0), (-1,-1), 0.5, COLOR_BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]
    if is_header:
        ts.extend([
            ('BACKGROUND', (0,0), (-1,0), COLOR_SLATE_DARK),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ])
        for r in range(1, len(data_rows)):
            bg = COLOR_SLATE_LIGHT if r % 2 == 1 else colors.white
            ts.append(('BACKGROUND', (0, r), (-1, r), bg))
    else:
        for r in range(len(data_rows)):
            bg = COLOR_SLATE_LIGHT if r % 2 == 1 else colors.white
            ts.append(('BACKGROUND', (0, r), (-1, r), bg))

    t.setStyle(TableStyle(ts))
    return t


def make_code_box(styles, code_text):
    """Wraps preformatted code or SQL in a styled dark container."""
    p = Preformatted(code_text.strip(), styles['CodeSnippet'])
    t = Table([[p]], colWidths=[PRINTABLE_WIDTH])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), COLOR_NAVY),
        ('BOX', (0,0), (-1,-1), 1, COLOR_SLATE_DARK),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    return t

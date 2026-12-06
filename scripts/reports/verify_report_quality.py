import os
import win32com.client

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
doc_path = os.path.join(ROOT_DIR, "docs", "reports", "ResQ_Food_Phase_I_Project_Report.docx")

word = win32com.client.Dispatch("Word.Application")
word.Visible = False

try:
    doc = word.Documents.Open(doc_path)
    
    # Compute statistics
    pages = doc.ComputeStatistics(2) # 2 = wdStatisticPages
    words = doc.ComputeStatistics(0) # 0 = wdStatisticWords
    chars = doc.ComputeStatistics(3) # 3 = wdStatisticCharactersWithSpaces
    paragraphs = doc.ComputeStatistics(4) # 4 = wdStatisticParagraphs
    
    print("=" * 50)
    print("WORD DOCUMENT AUDIT & VERIFICATION RESULTS")
    print("=" * 50)
    print(f"File Path: {doc_path}")
    print(f"Total Page Count: {pages}")
    print(f"Total Word Count: {words}")
    print(f"Total Characters (with spaces): {chars}")
    print(f"Total Paragraphs: {paragraphs}")
    print(f"Total Tables in Word: {doc.Tables.Count}")
    print(f"Total Inline Shapes / Figures in Word: {doc.InlineShapes.Count}")
    
    # Inspect first few section properties
    sec1 = doc.Sections(1)
    page_setup = sec1.PageSetup
    print(f"Left Margin: {page_setup.LeftMargin / 72.0:.2f} inches (Guideline: 1.25 in)")
    print(f"Right Margin: {page_setup.RightMargin / 72.0:.2f} inches (Guideline: 1.00 in)")
    print(f"Top Margin: {page_setup.TopMargin / 72.0:.2f} inches (Guideline: 1.00 in)")
    print(f"Bottom Margin: {page_setup.BottomMargin / 72.0:.2f} inches (Guideline: 1.00 in)")
    print(f"Page Width: {page_setup.PageWidth / 72.0:.2f} inches (A4: 8.27 in)")
    print(f"Page Height: {page_setup.PageHeight / 72.0:.2f} inches (A4: 11.69 in)")
    
    doc.Close(False)
finally:
    word.Quit()

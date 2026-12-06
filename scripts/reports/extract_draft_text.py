import docx
import os

src_path = r"C:\Users\niran\.gemini\antigravity\brain\0a2996d5-0be2-45cb-849e-767b5d84c784\.user_uploaded\media_1795883490701_49ab73fe.docx"
doc = docx.Document(src_path)

print(f"Total paragraphs: {len(doc.paragraphs)}")
print(f"Total tables: {len(doc.tables)}")

# Dump paragraphs by section
sections = {}
curr_section = "PREAMBLE"
sections[curr_section] = []

for i, p in enumerate(doc.paragraphs):
    text = p.text.strip()
    if not text:
        continue
    if text.startswith("CHAPTER ") and len(text) < 50:
        curr_section = text
        sections[curr_section] = []
    else:
        sections[curr_section].append((p.style.name, text))

for s, items in sections.items():
    print(f"{s}: {len(items)} items")

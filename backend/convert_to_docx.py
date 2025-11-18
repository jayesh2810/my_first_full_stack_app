import re
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_heading_style(document, text, level):
    """Add formatted heading"""
    if level == 1:
        heading = document.add_heading(text, level=1)
        heading.style.font.size = Pt(16)
        heading.style.font.bold = True
        heading.runs[0].font.color.rgb = RGBColor(0, 51, 102)
    elif level == 2:
        heading = document.add_heading(text, level=2)
        heading.style.font.size = Pt(14)
        heading.style.font.bold = True
        heading.runs[0].font.color.rgb = RGBColor(0, 102, 204)
    elif level == 3:
        heading = document.add_heading(text, level=3)
        heading.style.font.size = Pt(12)
        heading.style.font.bold = True
    else:
        heading = document.add_heading(text, level=level)
    return heading

def add_bullet_list(document, items):
    """Add bullet list"""
    for item in items:
        if item.strip():
            para = document.add_paragraph(item.strip(), style='List Bullet')
            para.style.font.size = Pt(11)

def add_numbered_list(document, items):
    """Add numbered list"""
    for item in items:
        if item.strip():
            para = document.add_paragraph(item.strip(), style='List Number')
            para.style.font.size = Pt(11)

def parse_markdown_to_docx(markdown_file, output_file):
    """Convert markdown to DOCX"""
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    
    with open(markdown_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # Skip empty lines (but keep some spacing)
        if not line:
            i += 1
            continue
        
        # Title (first line)
        if line.startswith('#') and 'HR Portal' in line:
            title = line.replace('#', '').strip()
            title_para = doc.add_heading(title, 0)
            title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            title_para.runs[0].font.color.rgb = RGBColor(0, 51, 102)
            title_para.runs[0].font.size = Pt(18)
            i += 1
            continue
        
        # Bold text at start (metadata)
        if line.startswith('**') and line.endswith('**'):
            text = line.replace('**', '').strip()
            para = doc.add_paragraph()
            run = para.add_run(text)
            run.bold = True
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(64, 64, 64)
            i += 1
            continue
        
        # Level 1 headings (##)
        if line.startswith('##') and not line.startswith('###'):
            heading_text = line.replace('##', '').strip()
            add_heading_style(doc, heading_text, 1)
            i += 1
            continue
        
        # Level 2 headings (###)
        if line.startswith('###'):
            heading_text = line.replace('###', '').strip()
            add_heading_style(doc, heading_text, 2)
            i += 1
            continue
        
        # Action items [ACTION: ...]
        if '[ACTION:' in line:
            action_text = line.replace('[ACTION:', '').replace(']', '').strip()
            para = doc.add_paragraph()
            run = para.add_run(f"[ACTION: {action_text}]")
            run.italic = True
            run.font.color.rgb = RGBColor(0, 128, 0)
            i += 1
            continue
        
        # Bullet lists starting with - or *
        if line.startswith('-') or line.startswith('*'):
            bullet_items = []
            while i < len(lines) and (lines[i].strip().startswith('-') or lines[i].strip().startswith('*')):
                item = lines[i].strip()[1:].strip()
                bullet_items.append(item)
                i += 1
            add_bullet_list(doc, bullet_items)
            continue
        
        # Numbered lists
        if re.match(r'^\d+\.', line):
            numbered_items = []
            while i < len(lines) and re.match(r'^\d+\.', lines[i].strip()):
                item = re.sub(r'^\d+\.\s*', '', lines[i].strip())
                numbered_items.append(item)
                i += 1
            add_numbered_list(doc, numbered_items)
            continue
        
        # Bold labels followed by text
        if '**' in line:
            # Extract bold text and regular text
            parts = re.split(r'\*\*([^*]+)\*\*', line)
            para = doc.add_paragraph()
            for idx, part in enumerate(parts):
                if idx % 2 == 0:  # Regular text
                    if part.strip():
                        para.add_run(part)
                else:  # Bold text
                    run = para.add_run(part)
                    run.bold = True
            i += 1
            continue
        
        # Regular paragraphs
        if line:
            # Check for quoted text (lines starting with ")
            if line.startswith('"') and line.endswith('"'):
                para = doc.add_paragraph()
                run = para.add_run(line)
                run.italic = True
                para.style.font.size = Pt(11)
            else:
                doc.add_paragraph(line)
            i += 1
    
    # Save document
    doc.save(output_file)
    print(f"✅ Successfully converted {markdown_file} to {output_file}")

if __name__ == "__main__":
    parse_markdown_to_docx("DEMO_SCRIPT.md", "DEMO_SCRIPT.docx")


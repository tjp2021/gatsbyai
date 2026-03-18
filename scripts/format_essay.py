"""Convert markdown essays to properly formatted MLA academic PDFs."""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re
import sys
import os


def add_page_number(doc):
    """Add page numbers to footer (right-aligned)."""
    for section in doc.sections:
        footer = section.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run = p.add_run()
        fld = OxmlElement('w:fldSimple')
        fld.set(qn('w:instr'), 'PAGE')
        run._element.append(fld)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)


def add_page_break(doc):
    """Add a page break."""
    p = doc.add_paragraph()
    run = p.add_run()
    br = OxmlElement('w:br')
    br.set(qn('w:type'), 'page')
    run._element.append(br)


def is_long_quote(text):
    """Check if a quote is long enough for block format (4+ lines / 40+ words)."""
    # Find quoted passages
    quotes = re.findall(r'"([^"]{200,})"', text)
    return len(quotes) > 0


def add_formatted_paragraph(doc, text, first_line_indent=True, is_block_quote=False):
    """Add a paragraph with proper formatting and inline italics."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 2.0
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)

    if is_block_quote:
        pf.left_indent = Inches(0.5)
        pf.first_line_indent = Inches(0)
    elif first_line_indent:
        pf.first_line_indent = Inches(0.5)

    # Split on italics markers
    parts = re.split(r'(\*[^*]+\*)', text)
    for part in parts:
        if part.startswith('*') and part.endswith('*'):
            run = p.add_run(part[1:-1])
            run.italic = True
        else:
            run = p.add_run(part)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)

    return p


def md_to_docx(md_path, docx_path):
    doc = Document()

    # Set default style
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)
    style.paragraph_format.line_spacing = 2.0
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.space_before = Pt(0)

    # Set margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Add page numbers
    add_page_number(doc)

    with open(md_path) as f:
        content = f.read()

    lines = content.split('\n')
    is_first_heading = True
    is_works_cited = False

    for i, line in enumerate(lines):
        line = line.rstrip()

        # Skip empty lines
        if line.strip() == '':
            continue

        # Section headers
        if line.startswith('## '):
            title = line[3:].strip()

            # Check if this is Works Cited
            if any(wc in title for wc in ['Works Cited', 'Obras Citadas', '引用文献']):
                is_works_cited = True
                add_page_break(doc)
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pf = p.paragraph_format
                pf.line_spacing = 2.0
                pf.space_after = Pt(0)
                pf.space_before = Pt(0)
                run = p.add_run(title)
                run.font.name = 'Times New Roman'
                run.font.size = Pt(12)
                run.bold = True
                continue

            if is_first_heading:
                # First heading = essay title, centered, not bold per MLA
                # But bold is acceptable for section papers
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pf = p.paragraph_format
                pf.line_spacing = 2.0
                pf.space_after = Pt(0)
                pf.space_before = Pt(0)
                pf.first_line_indent = Inches(0)
                run = p.add_run(title)
                run.font.name = 'Times New Roman'
                run.font.size = Pt(14)
                run.bold = True
                is_first_heading = False

                # Add a blank line after title
                p2 = doc.add_paragraph()
                p2.paragraph_format.line_spacing = 2.0
                p2.paragraph_format.space_after = Pt(0)
                p2.paragraph_format.space_before = Pt(0)
            else:
                # Subsequent section headers - centered, bold
                # Add spacing before section header
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pf = p.paragraph_format
                pf.line_spacing = 2.0
                pf.space_before = Pt(12)
                pf.space_after = Pt(0)
                pf.first_line_indent = Inches(0)
                run = p.add_run(title)
                run.font.name = 'Times New Roman'
                run.font.size = Pt(12)
                run.bold = True
            continue

        # Works Cited entries - hanging indent
        if is_works_cited:
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.line_spacing = 2.0
            pf.space_after = Pt(0)
            pf.space_before = Pt(0)
            pf.left_indent = Inches(0.5)
            pf.first_line_indent = Inches(-0.5)  # Hanging indent

            # Handle italics in Works Cited
            parts = re.split(r'(\*[^*]+\*)', line)
            for part in parts:
                if part.startswith('*') and part.endswith('*'):
                    run = p.add_run(part[1:-1])
                    run.italic = True
                else:
                    run = p.add_run(part)
                run.font.name = 'Times New Roman'
                run.font.size = Pt(12)
            continue

        # Regular body paragraphs with first-line indent
        add_formatted_paragraph(doc, line, first_line_indent=True)

    doc.save(docx_path)
    print(f'  Created {docx_path}')


if __name__ == '__main__':
    base = 'outputs/final_submission'
    for name in ['essay_english', 'essay_spanish', 'essay_mandarin']:
        md_path = os.path.join(base, f'{name}.md')
        docx_path = os.path.join(base, f'{name}.docx')
        print(f'Formatting {name}...')
        md_to_docx(md_path, docx_path)
    print('Done.')

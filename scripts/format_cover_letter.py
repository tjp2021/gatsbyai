"""Generate cover letter as formatted DOCX — proper business letter."""

import os

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


def create_cover_letter(docx_path):
    doc = Document()

    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)
    style.paragraph_format.line_spacing = 1.0
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.space_before = Pt(0)

    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    def add_line(text, bold=False, font_size=12):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.line_spacing = 1.0
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(font_size)
        run.bold = bold
        return p

    def add_spacer(pts=12):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.line_spacing = 1.0
        run = p.add_run()
        run.font.size = Pt(pts)

    def add_body(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = p.paragraph_format
        pf.space_after = Pt(12)
        pf.space_before = Pt(0)
        pf.line_spacing = 1.15
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        return p

    # Name — larger, bold, centered
    p = add_line('Timothy Young Joo', bold=True, font_size=16)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Contact info, centered
    # Contact details come from env so they never live in source control.
    contact = os.environ.get('COVER_LETTER_CONTACT', 'Austin, TX | linkedin.com/in/timothyyjoo')
    p = add_line(contact)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Spacer after header
    add_spacer(24)

    # Date
    add_line('March 18, 2026')

    # Spacer
    add_spacer(12)

    # Addressee
    add_line('Sam Corcos')
    add_line('Department of the Treasury')

    # Spacer
    add_spacer(12)

    # RE line
    add_line('RE: IT Specialist (AI) — Announcement No. 26-DO-12891471-DH', bold=True)

    # Spacer
    add_spacer(12)

    # Salutation
    add_line('Dear Mr. Corcos,')

    # Spacer before body
    add_spacer(6)

    # Body paragraphs
    add_body(
        'I am writing to apply for the IT Specialist (Artificial Intelligence) position. '
        'This is the first time in my career that I have seen a federal role where my skill set '
        'could directly serve the American people, and I want to contribute.'
    )

    add_body(
        'I recently completed Gauntlet AI, an intensive 12-week program (80-100 hours per week) '
        'focused on building AI agents, multi-agent systems, and MCP servers. As an AI Fellow at '
        'Alpha School, I built BrainFlowy, a full-stack AI application that converts voice recordings '
        'into structured notes using React, Whisper, and the OpenAI API. At FitRankings, I drove '
        'security hardening of backend APIs and authentication protocols that enabled the company '
        'to secure contracts with the US Air Force and US Space Force.'
    )

    add_body(
        'For the supplementary materials required by this application, I built GatsbyAI: a multi-agent '
        'system that generates the 10-page literary analysis and translations. I engineered a pipeline '
        'of six coordinated AI agents with 33 automated evaluation checks, retry logic with eval-driven '
        'feedback loops, and human-in-the-loop escalation. The source code is available at '
        'github.com/tjp2021/gatsbyai.'
    )

    add_body(
        'I am committed to improving government efficiency and serving the American public. '
        'Thank you for your time and consideration.'
    )

    # Spacer before closing
    add_spacer(12)

    # Closing
    add_line('Respectfully,')
    add_spacer(6)
    add_line('/s/ Timothy Young Joo')

    doc.save(docx_path)
    print(f'Created {docx_path}')


if __name__ == '__main__':
    create_cover_letter('outputs/final_submission/cover_letter.docx')

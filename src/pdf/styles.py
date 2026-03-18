"""CSS styling constants for PDF generation."""

from src.config import PDF_CONFIG


def get_essay_css() -> str:
    """Generate CSS for essay PDF based on configuration."""
    cfg = PDF_CONFIG
    return f"""
@page {{
    size: {cfg.page_size};
    margin: {cfg.margin_inches}in;
}}

body {{
    font-family: "{cfg.font_family}", "Times", serif;
    font-size: {cfg.font_size_pt}pt;
    line-height: {cfg.line_spacing};
    text-align: {cfg.text_align};
    color: #000000;
}}

p {{
    text-indent: {cfg.paragraph_indent_inches}in;
    margin: 0;
    padding: 0;
}}

p:first-of-type {{
    text-indent: 0;
}}

h1 {{
    font-size: {cfg.font_size_pt + 4}pt;
    font-weight: bold;
    text-align: center;
    margin-bottom: 24pt;
    text-indent: 0;
}}

h2 {{
    font-size: {cfg.font_size_pt + 2}pt;
    font-weight: bold;
    margin-top: 18pt;
    margin-bottom: 12pt;
    text-indent: 0;
}}

h3 {{
    font-size: {cfg.font_size_pt}pt;
    font-weight: bold;
    font-style: italic;
    margin-top: 12pt;
    margin-bottom: 6pt;
    text-indent: 0;
}}

blockquote {{
    margin-left: {cfg.paragraph_indent_inches * 2}in;
    margin-right: {cfg.paragraph_indent_inches}in;
    font-style: italic;
}}
"""

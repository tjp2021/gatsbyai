"""PDF generator using WeasyPrint."""

import logging
from pathlib import Path

from src.config import PDF_CONFIG
from src.pdf.styles import get_essay_css

logger = logging.getLogger(__name__)


class PDFGenerator:
    """Generates formatted PDFs from essay text.

    Uses WeasyPrint to render HTML templates with CSS styling
    that matches academic paper formatting requirements.
    """

    def __init__(self) -> None:
        self.config = PDF_CONFIG
        self._template_dir = Path(__file__).parent / "templates"

    def generate_essay_pdf(self, essay_text: str, output_path: Path) -> Path:
        """Generate a PDF of the essay.

        Args:
            essay_text: The essay in markdown/text format.
            output_path: Where to save the PDF.

        Returns:
            Path to the generated PDF.
        """
        # TODO: Implement PDF generation
        # 1. Load essay.html template
        # 2. Convert markdown to HTML paragraphs
        # 3. Apply CSS styles
        # 4. Render with WeasyPrint
        raise NotImplementedError("PDF generation not yet implemented")

    def generate_summary_pdf(self, summary_text: str, output_path: Path) -> Path:
        """Generate a PDF of the summary.

        Args:
            summary_text: The summary text.
            output_path: Where to save the PDF.

        Returns:
            Path to the generated PDF.
        """
        # TODO: Implement summary PDF generation
        raise NotImplementedError("Summary PDF generation not yet implemented")

    def _text_to_html(self, text: str) -> str:
        """Convert plain text to HTML paragraphs."""
        paragraphs = text.split("\n\n")
        html_parts = []
        for p in paragraphs:
            p = p.strip()
            if p:
                # Handle headers
                if p.startswith("# "):
                    html_parts.append(f"<h1>{p[2:]}</h1>")
                elif p.startswith("## "):
                    html_parts.append(f"<h2>{p[3:]}</h2>")
                elif p.startswith("### "):
                    html_parts.append(f"<h3>{p[4:]}</h3>")
                else:
                    html_parts.append(f"<p>{p}</p>")
        return "\n".join(html_parts)

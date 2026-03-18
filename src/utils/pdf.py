"""PDF generation utilities."""

from pathlib import Path

from src.config import PDF_CONFIG


def generate_pdf(
    html_content: str,
    output_path: Path,
) -> Path:
    """Generate a PDF from HTML content using WeasyPrint.

    Args:
        html_content: The HTML string to render.
        output_path: Where to save the PDF.

    Returns:
        Path to the generated PDF.
    """
    # TODO: Implement with weasyprint
    # from weasyprint import HTML
    # HTML(string=html_content).write_pdf(str(output_path))
    raise NotImplementedError("PDF generation not yet implemented")


def estimate_page_count(word_count: int) -> float:
    """Estimate page count based on word count and PDF config.

    Uses standard estimate of ~250 words per page for double-spaced,
    12pt, Letter-size paper with 1-inch margins.
    """
    words_per_page = 250  # Standard for double-spaced 12pt
    return word_count / words_per_page

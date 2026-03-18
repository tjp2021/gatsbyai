"""Feedback loop helpers for the orchestrator."""

import logging

from src.models.research import Quote, ResearchOutput

logger = logging.getLogger(__name__)


def merge_research(
    original: ResearchOutput,
    additional: ResearchOutput,
) -> ResearchOutput:
    """Merge additional research quotes into the original set.

    Deduplicates by quote text (normalized). The original quotes take
    precedence if there are duplicates.

    Args:
        original: The original research output.
        additional: New quotes from targeted search.

    Returns:
        Merged ResearchOutput.
    """
    existing_texts = {q.text.strip().lower() for q in original.quotes}
    new_quotes: list[Quote] = list(original.quotes)

    added_count = 0
    for quote in additional.quotes:
        normalized = quote.text.strip().lower()
        if normalized not in existing_texts:
            new_quotes.append(quote)
            existing_texts.add(normalized)
            added_count += 1
        else:
            logger.debug(f"Skipping duplicate quote: '{quote.text[:50]}...'")

    logger.info(
        f"Merged research: {len(original.quotes)} original + "
        f"{added_count} new = {len(new_quotes)} total"
    )

    return ResearchOutput(quotes=new_quotes)

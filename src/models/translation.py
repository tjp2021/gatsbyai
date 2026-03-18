"""Translation agent data models."""

from dataclasses import dataclass


@dataclass
class TranslationOutput:
    """Output from the translator agent."""

    essay_text: str
    summary: str
    language: str  # e.g., "spanish", "mandarin"
    word_count: int = 0
    summary_word_count: int = 0

    def __post_init__(self) -> None:
        if not self.word_count:
            self.word_count = len(self.essay_text.split())
        if not self.summary_word_count:
            self.summary_word_count = len(self.summary.split())

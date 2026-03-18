"""Writing agent data models."""

from dataclasses import dataclass, field


@dataclass
class SectionOutput:
    """Output from a single section writer."""

    section_id: str
    section_type: str  # "introduction", "body", "conclusion"
    title: str
    content: str
    word_count: int = 0

    def __post_init__(self) -> None:
        if not self.word_count:
            self.word_count = len(self.content.split())


@dataclass
class WritingOutput:
    """Complete essay output from the synthesizer."""

    essay_text: str
    summary: str
    thesis: str
    sections: list[SectionOutput] = field(default_factory=list)
    word_count: int = 0
    summary_word_count: int = 0

    def __post_init__(self) -> None:
        if not self.word_count:
            self.word_count = len(self.essay_text.split())
        if not self.summary_word_count:
            self.summary_word_count = len(self.summary.split())

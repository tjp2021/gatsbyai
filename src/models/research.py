"""Research agent data models."""

from dataclasses import dataclass, field

from src.models.enums import MetaphorTheme


@dataclass
class Quote:
    """A single quote extracted from The Great Gatsby."""

    text: str
    theme: MetaphorTheme
    chapter: int
    context: str
    page_reference: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.chapter, int) or not (1 <= self.chapter <= 9):
            raise ValueError(f"Chapter must be an integer 1-9, got {self.chapter}")
        if not self.text.strip():
            raise ValueError("Quote text cannot be empty")


@dataclass
class ResearchOutput:
    """Output from the research agent: a collection of verified quotes."""

    quotes: list[Quote] = field(default_factory=list)

    @property
    def total_quotes(self) -> int:
        return len(self.quotes)

    @property
    def themes_covered(self) -> set[MetaphorTheme]:
        return {q.theme for q in self.quotes}

    @property
    def quotes_by_theme(self) -> dict[MetaphorTheme, list[Quote]]:
        result: dict[MetaphorTheme, list[Quote]] = {t: [] for t in MetaphorTheme}
        for q in self.quotes:
            result[q.theme].append(q)
        return result

    @property
    def quotes_by_chapter(self) -> dict[int, list[Quote]]:
        result: dict[int, list[Quote]] = {}
        for q in self.quotes:
            result.setdefault(q.chapter, []).append(q)
        return result


@dataclass
class TargetedSearchRequest:
    """Request for additional quotes on specific themes."""

    themes: list[MetaphorTheme]
    existing_quotes: list[Quote] = field(default_factory=list)
    min_additional_per_theme: int = 3

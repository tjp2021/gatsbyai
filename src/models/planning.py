"""Planning agent data models."""

from dataclasses import dataclass, field

from src.models.enums import MetaphorTheme
from src.models.research import Quote


@dataclass
class EssayRequirements:
    """Configuration for essay constraints. Passed to Planner."""

    total_word_min: int = 1500
    total_word_max: int = 2900
    page_target_min: int = 9
    page_target_max: int = 11
    summary_word_min: int = 180
    summary_word_max: int = 220
    section_defaults: dict[str, int] = field(
        default_factory=lambda: {
            "introduction": 500,
            "body": 800,
            "conclusion": 500,
        }
    )


@dataclass
class SectionPlan:
    """Plan for a single section of the essay."""

    section_id: str
    section_type: str  # "introduction", "body", "conclusion"
    title: str
    themes: list[MetaphorTheme]
    assigned_quotes: list[Quote]
    word_target: int
    requirements: str
    thesis: str  # Propagated from EssayPlan for consistency

    def __post_init__(self) -> None:
        if self.section_type not in ("introduction", "body", "conclusion"):
            raise ValueError(
                f"section_type must be 'introduction', 'body', or 'conclusion', "
                f"got '{self.section_type}'"
            )


@dataclass
class EssayPlan:
    """Complete essay plan produced by the planner agent."""

    thesis: str
    sections: list[SectionPlan] = field(default_factory=list)
    requirements: EssayRequirements = field(default_factory=EssayRequirements)

    @property
    def total_word_target(self) -> int:
        return sum(s.word_target for s in self.sections)

    @property
    def introduction(self) -> SectionPlan | None:
        for s in self.sections:
            if s.section_type == "introduction":
                return s
        return None

    @property
    def conclusion(self) -> SectionPlan | None:
        for s in self.sections:
            if s.section_type == "conclusion":
                return s
        return None

    @property
    def body_sections(self) -> list[SectionPlan]:
        return [s for s in self.sections if s.section_type == "body"]

    @property
    def all_themes(self) -> set[MetaphorTheme]:
        themes: set[MetaphorTheme] = set()
        for s in self.sections:
            themes.update(s.themes)
        return themes

    @property
    def all_assigned_quotes(self) -> list[Quote]:
        quotes: list[Quote] = []
        for s in self.sections:
            quotes.extend(s.assigned_quotes)
        return quotes

"""Shared pytest fixtures for GatsbyAI tests."""

import pytest

from src.models.enums import MetaphorTheme
from src.models.eval_types import Check, EvalResult, RetryFeedback
from src.models.planning import EssayPlan, EssayRequirements, SectionPlan
from src.models.research import Quote, ResearchOutput
from src.models.writing import SectionOutput, WritingOutput
from src.models.critique import CritiqueIssue, CritiqueOutput
from src.models.translation import TranslationOutput


# --- Sample Gatsby Text (excerpt for testing) ---

SAMPLE_GATSBY_TEXT = """
In my younger and more vulnerable years my father gave me some advice that I've
been turning over in my mind ever since. "Whenever you feel like criticizing anyone,"
he told me, "just remember that all the people in this world haven't had the advantages
that you've had."

Gatsby believed in the green light, the orgastic future that year by year recedes
before us. It eluded us then, but that's no matter--to-morrow we will run faster,
stretch out our arms farther. . . . And one fine morning----

So we beat on, boats against the current, borne back ceaselessly into the past.

The eyes of Doctor T. J. Eckleburg are blue and gigantic--their retinas are one yard
high. They look out of no face, but, instead, from a pair of enormous yellow spectacles
which pass over a non-existent nose.

This is a valley of ashes--a fantastic farm where ashes grow like wheat into ridges
and hills and grotesque gardens; where ashes take the forms of houses and chimneys
and rising smoke and, finally, with a transcendent effort, of ash-grey men, who move
dimly and already crumbling through the powdery air.

I lived at West Egg, the--well, the less fashionable of the two, though this is a
most superficial tag to express the bizarre and not a little sinister contrast between them.

In his blue gardens men and girls came and went like moths among the whisperings and
the champagne and the stars.

The rain cooled about half-past three to a damp mist, through which occasional thin
drops swam like dew.

He had one of those rare smiles with a quality of eternal reassurance in it, that you
may come across four or five times in life.
""".strip()


@pytest.fixture
def gatsby_text() -> str:
    """Provide sample Gatsby text for testing."""
    return SAMPLE_GATSBY_TEXT


@pytest.fixture
def sample_quote() -> Quote:
    """Provide a single sample quote."""
    return Quote(
        text="Gatsby believed in the green light, the orgastic future that year by year recedes before us",
        theme=MetaphorTheme.GREEN_LIGHT,
        chapter=9,
        context="Nick's final reflection on Gatsby's dream",
    )


@pytest.fixture
def sample_quotes() -> list[Quote]:
    """Provide a set of sample quotes covering multiple themes."""
    return [
        Quote(
            text="Gatsby believed in the green light, the orgastic future that year by year recedes before us",
            theme=MetaphorTheme.GREEN_LIGHT,
            chapter=9,
            context="Nick's final reflection",
        ),
        Quote(
            text="The eyes of Doctor T. J. Eckleburg are blue and gigantic--their retinas are one yard high",
            theme=MetaphorTheme.ECKLEBURG_EYES,
            chapter=2,
            context="Description of the billboard",
        ),
        Quote(
            text="This is a valley of ashes--a fantastic farm where ashes grow like wheat into ridges and hills and grotesque gardens",
            theme=MetaphorTheme.VALLEY_OF_ASHES,
            chapter=2,
            context="Description of the wasteland between the Eggs and New York",
        ),
        Quote(
            text="I lived at West Egg, the--well, the less fashionable of the two, though this is a most superficial tag to express the bizarre and not a little sinister contrast between them",
            theme=MetaphorTheme.EAST_WEST_EGG,
            chapter=1,
            context="Nick describes the social divide",
        ),
        Quote(
            text="In his blue gardens men and girls came and went like moths among the whisperings and the champagne and the stars",
            theme=MetaphorTheme.GATSBYS_PARTIES,
            chapter=3,
            context="Description of Gatsby's lavish parties",
        ),
        Quote(
            text="The rain cooled about half-past three to a damp mist, through which occasional thin drops swam like dew",
            theme=MetaphorTheme.WEATHER,
            chapter=5,
            context="Weather during Gatsby and Daisy's reunion",
        ),
        Quote(
            text="He had one of those rare smiles with a quality of eternal reassurance in it, that you may come across four or five times in life",
            theme=MetaphorTheme.COLORS,
            chapter=3,
            context="Nick's first encounter with Gatsby",
        ),
    ]


@pytest.fixture
def sample_research_output(sample_quotes: list[Quote]) -> ResearchOutput:
    """Provide a sample research output."""
    return ResearchOutput(quotes=sample_quotes)


@pytest.fixture
def sample_requirements() -> EssayRequirements:
    """Provide default essay requirements."""
    return EssayRequirements()


@pytest.fixture
def sample_section_plan(sample_quotes: list[Quote]) -> SectionPlan:
    """Provide a sample section plan."""
    return SectionPlan(
        section_id="body_1",
        section_type="body",
        title="The Green Light and the Eyes of Eckleburg",
        themes=[MetaphorTheme.GREEN_LIGHT, MetaphorTheme.ECKLEBURG_EYES],
        assigned_quotes=sample_quotes[:2],
        word_target=500,
        requirements="Analyze the contrast between hope and judgment",
        thesis="Fitzgerald uses symbolic imagery to expose the moral hollowness beneath the American Dream's gleaming surface.",
    )


@pytest.fixture
def sample_section_output() -> SectionOutput:
    """Provide a sample section output."""
    return SectionOutput(
        section_id="body_1",
        section_type="body",
        title="The Green Light and the Eyes of Eckleburg",
        content="This is sample section content for testing purposes.",
    )


@pytest.fixture
def sample_writing_output() -> WritingOutput:
    """Provide a sample writing output."""
    return WritingOutput(
        essay_text="This is a sample essay for testing. " * 100,
        summary="This is a sample summary for testing purposes. " * 10,
        thesis="Fitzgerald uses symbolic imagery to expose the moral hollowness beneath the American Dream.",
    )


@pytest.fixture
def sample_critique_output() -> CritiqueOutput:
    """Provide a sample critique output."""
    return CritiqueOutput(
        overall_assessment="needs_revision",
        critical_issues=[
            CritiqueIssue(
                location="introduction",
                issue="Thesis is not clearly stated",
                suggestion="Add an explicit thesis statement in the second paragraph",
                critical=True,
            ),
        ],
        minor_issues=[
            CritiqueIssue(
                location="body_2",
                issue="Abrupt transition from previous section",
                suggestion="Add a transitional sentence",
                critical=False,
            ),
        ],
    )


@pytest.fixture
def sample_eval_result() -> EvalResult:
    """Provide a sample eval result that passes."""
    return EvalResult(
        checks=[
            Check(
                id="TEST-001",
                name="Test check",
                passed=True,
                critical=True,
                reasoning="Test passed",
            ),
        ]
    )


@pytest.fixture
def sample_failed_eval_result() -> EvalResult:
    """Provide a sample eval result that fails."""
    return EvalResult(
        checks=[
            Check(
                id="TEST-001",
                name="Test check",
                passed=False,
                critical=True,
                reasoning="Test failed",
                suggestion="Fix it",
            ),
        ]
    )

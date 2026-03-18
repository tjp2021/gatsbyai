"""Pipeline state management."""

from dataclasses import dataclass, field

from src.models.eval_types import EvalResult
from src.models.planning import EssayPlan, EssayRequirements
from src.models.research import ResearchOutput
from src.models.translation import TranslationOutput
from src.models.writing import SectionOutput, WritingOutput


@dataclass
class PipelineState:
    """Mutable state object passed through pipeline phases."""

    # --- Input ---
    gatsby_text: str
    requirements: EssayRequirements

    # --- Phase Outputs (populated as pipeline progresses) ---
    research_output: ResearchOutput | None = None
    essay_plan: EssayPlan | None = None
    section_outputs: list[SectionOutput] = field(default_factory=list)
    writing_output: WritingOutput | None = None
    spanish_output: TranslationOutput | None = None
    mandarin_output: TranslationOutput | None = None

    # --- Eval Results ---
    research_eval: EvalResult | None = None
    planner_eval: EvalResult | None = None
    section_evals: list[EvalResult] = field(default_factory=list)
    writing_eval: EvalResult | None = None
    translation_evals: dict[str, EvalResult] = field(default_factory=dict)

    # --- Tracking ---
    feedback_loops_used: int = 0
    retries_by_agent: dict[str, int] = field(default_factory=dict)
    errors: list[tuple[str, Exception]] = field(default_factory=list)

    # --- Human Review ---
    needs_human_review: bool = False
    human_review_reasons: list[str] = field(default_factory=list)


@dataclass
class PipelineResult:
    """Final result of the pipeline execution."""

    # Outputs
    english_essay: str | None
    english_summary: str | None
    spanish_output: TranslationOutput | None
    mandarin_output: TranslationOutput | None

    # Status
    success: bool
    needs_human_review: bool
    human_review_reasons: list[str]
    warnings: list[str]

    # Diagnostics
    total_retries: int
    feedback_loops_used: int
    errors: list[tuple[str, str]]  # (agent, error_message)

    @staticmethod
    def from_state(state: PipelineState) -> "PipelineResult":
        """Build a PipelineResult from the final pipeline state."""
        warnings: list[str] = []

        # Collect warnings from non-critical eval failures
        for eval_result in [
            state.research_eval,
            state.planner_eval,
            state.writing_eval,
        ]:
            if eval_result:
                for w in eval_result.warnings:
                    warnings.append(f"[{w.id}] {w.name}: {w.reasoning}")

        for section_eval in state.section_evals:
            for w in section_eval.warnings:
                warnings.append(f"[{w.id}] {w.name}: {w.reasoning}")

        for lang, t_eval in state.translation_evals.items():
            for w in t_eval.warnings:
                warnings.append(f"[{lang}] [{w.id}] {w.name}: {w.reasoning}")

        total_retries = sum(state.retries_by_agent.values())

        return PipelineResult(
            english_essay=state.writing_output.essay_text if state.writing_output else None,
            english_summary=state.writing_output.summary if state.writing_output else None,
            spanish_output=state.spanish_output,
            mandarin_output=state.mandarin_output,
            success=not state.needs_human_review and state.writing_output is not None,
            needs_human_review=state.needs_human_review,
            human_review_reasons=state.human_review_reasons,
            warnings=warnings,
            total_retries=total_retries,
            feedback_loops_used=state.feedback_loops_used,
            errors=[(agent, str(err)) for agent, err in state.errors],
        )

"""Main pipeline orchestrator."""

import asyncio
import logging

from src.config import MAX_FEEDBACK_LOOPS, MAX_RETRIES, MAX_SELF_CRITIQUE_CYCLES
from src.models.enums import MetaphorTheme
from src.models.errors import AgentError
from src.models.planning import EssayRequirements
from src.models.research import TargetedSearchRequest
from src.orchestrator.feedback_loop import merge_research
from src.orchestrator.registry import AgentRegistry, EvalRegistry, Services
from src.orchestrator.retry import run_with_retry
from src.orchestrator.state import PipelineResult, PipelineState
from src.services.tracing import LangfuseTracer

logger = logging.getLogger(__name__)


class Orchestrator:
    """Pipeline coordinator. Delegates to phase methods.

    Pattern: Phase-Based Pipeline with State Object
    - Each phase is a separate method (testable independently)
    - PipelineState passed through and returned
    - Feedback loop is explicit for-loop with clear re-entry
    """

    def __init__(
        self,
        agents: AgentRegistry,
        evals: EvalRegistry,
        services: Services,
        langfuse: LangfuseTracer,
    ) -> None:
        self.agents = agents
        self.evals = evals
        self.services = services
        self.langfuse = langfuse

    # --- Top-Level Entry Point --------------------------------

    async def run_pipeline(
        self,
        gatsby_text: str,
        requirements: EssayRequirements | None = None,
    ) -> PipelineResult:
        """Main entry point. Coordinates all phases.

        Args:
            gatsby_text: Full text of The Great Gatsby.
            requirements: Essay constraints (uses defaults if None).

        Returns:
            PipelineResult with all outputs and diagnostics.
        """
        # TODO: Implement full pipeline orchestration
        # 1. Initialize state
        # 2. Run research phase
        # 3. Run writing phase (with feedback loop)
        # 4. Run translation phase
        # 5. Build and return PipelineResult
        if requirements is None:
            requirements = EssayRequirements()

        state = PipelineState(
            gatsby_text=gatsby_text,
            requirements=requirements,
        )

        with self.langfuse.trace("gatsby_analysis"):
            # Phase 1: Research
            state = await self._run_research_phase(state)

            # Phase 2: Writing (plan -> sections -> synthesize -> critique -> eval)
            # Includes feedback loop for weak themes
            state = await self._run_writing_phase(state)

            # Phase 3: Translation (parallel Spanish + Mandarin)
            if state.writing_output is not None:
                state = await self._run_translation_phase(state)

        return PipelineResult.from_state(state)

    # --- Phase Methods ----------------------------------------

    async def _run_research_phase(self, state: PipelineState) -> PipelineState:
        """Phase 1: Extract quotes from source text."""
        # TODO: Implement research phase with retry
        # 1. Run research agent with eval-based retry
        # 2. Store results in state
        with self.langfuse.span("research"):
            try:
                output, eval_result = await run_with_retry(
                    agent=self.agents.research,
                    eval_fn=self.evals.research,
                    max_retries=MAX_RETRIES["research"],
                    langfuse=self.langfuse,
                    agent_args=(state.gatsby_text,),
                    eval_args=(state.gatsby_text,),
                )
                state.research_output = output
                state.research_eval = eval_result
            except AgentError as e:
                state.errors.append(("research", e))
                state.needs_human_review = True
                state.human_review_reasons.append(str(e))

        return state

    async def _run_writing_phase(self, state: PipelineState) -> PipelineState:
        """Phase 2: Plan, write, synthesize, critique, evaluate.

        Contains the feedback loop: if W-009 fails (weak themes),
        run targeted research and re-run from planning.
        """
        # TODO: Implement writing phase with feedback loop
        if state.research_output is None:
            state.needs_human_review = True
            state.human_review_reasons.append("Research phase failed; cannot proceed to writing")
            return state

        for loop in range(MAX_FEEDBACK_LOOPS + 1):
            with self.langfuse.span(f"writing_loop_{loop}"):
                # Plan
                state = await self._run_planning(state)
                if state.essay_plan is None:
                    break

                # Write sections in parallel
                state = await self._run_sections_parallel(state)

                # Synthesize
                state = await self._run_synthesis(state)
                if state.writing_output is None:
                    break

                # Self-critique cycle
                state = await self._run_self_critique_cycle(state)

                # Writing eval
                with self.langfuse.span("writing_eval"):
                    eval_result = self.evals.writing(
                        state.writing_output,
                        state.research_output,
                        state.gatsby_text,
                    )
                    state.writing_eval = eval_result
                    logger.info(f"Writing eval:\n{eval_result.detailed_summary}")

                    if eval_result.all_critical_passed:
                        logger.info("Writing eval passed")
                        break

                    # Check for weak themes (W-009)
                    if eval_result.weak_themes and loop < MAX_FEEDBACK_LOOPS:
                        logger.info(
                            f"Feedback loop {loop + 1}: weak themes "
                            f"{[t.value for t in eval_result.weak_themes]}"
                        )
                        state = await self._run_targeted_research(
                            state, eval_result.weak_themes
                        )
                        state.feedback_loops_used += 1
                    else:
                        # Max loops reached or no weak themes to fix
                        if not eval_result.all_critical_passed:
                            state.needs_human_review = True
                            state.human_review_reasons.append(
                                f"Writing eval failed after {loop + 1} attempts: "
                                f"{eval_result.summary}"
                            )
                        break

        return state

    async def _run_translation_phase(self, state: PipelineState) -> PipelineState:
        """Phase 3: Translate to Spanish and Mandarin in parallel."""
        # TODO: Implement parallel translation with retry
        if state.writing_output is None:
            return state

        with self.langfuse.span("translation"):
            # Run Spanish and Mandarin translations in parallel
            spanish_task = self._translate_single(state, "spanish")
            mandarin_task = self._translate_single(state, "mandarin")

            results = await asyncio.gather(
                spanish_task, mandarin_task, return_exceptions=True
            )

            for result in results:
                if isinstance(result, Exception):
                    state.errors.append(("translator", result))
                    state.needs_human_review = True
                    state.human_review_reasons.append(f"Translation error: {result}")

        return state

    async def _translate_single(
        self, state: PipelineState, language: str
    ) -> None:
        """Translate to a single language with eval retry."""
        # TODO: Implement single-language translation with retry
        assert state.writing_output is not None

        with self.langfuse.span(f"translate_{language}"):
            try:
                output, eval_result = await run_with_retry(
                    agent=self.agents.translator,
                    eval_fn=self.evals.translation,
                    max_retries=MAX_RETRIES["translator"],
                    langfuse=self.langfuse,
                    agent_args=(state.writing_output, language),
                    eval_args=(state.writing_output, language),
                )

                if language == "spanish":
                    state.spanish_output = output
                elif language == "mandarin":
                    state.mandarin_output = output

                state.translation_evals[language] = eval_result

            except AgentError as e:
                state.errors.append(("translator", e))
                state.needs_human_review = True
                state.human_review_reasons.append(
                    f"{language} translation failed: {e}"
                )

    # --- Sub-Phase Methods ------------------------------------

    async def _run_planning(self, state: PipelineState) -> PipelineState:
        """Create essay plan from research."""
        # TODO: Implement planning with retry
        assert state.research_output is not None

        with self.langfuse.span("planning"):
            try:
                output, eval_result = await run_with_retry(
                    agent=self.agents.planner,
                    eval_fn=self.evals.planner,
                    max_retries=MAX_RETRIES["planner"],
                    langfuse=self.langfuse,
                    agent_args=(state.research_output, state.requirements),
                    eval_args=(state.research_output, state.requirements),
                )
                state.essay_plan = output
                state.planner_eval = eval_result
            except AgentError as e:
                state.errors.append(("planner", e))
                state.needs_human_review = True
                state.human_review_reasons.append(str(e))

        return state

    async def _run_sections_parallel(self, state: PipelineState) -> PipelineState:
        """Run all section writers concurrently via asyncio.gather."""
        # TODO: Implement parallel section writing with individual eval retry
        if state.essay_plan is None:
            return state

        with self.langfuse.span("writing_sections"):
            tasks = []
            for section_plan in state.essay_plan.sections:
                tasks.append(
                    self._write_single_section(section_plan, state.gatsby_text)
                )

            results = await asyncio.gather(*tasks, return_exceptions=True)

            state.section_outputs = []
            state.section_evals = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    state.errors.append(("section_writer", result))
                    state.needs_human_review = True
                    state.human_review_reasons.append(
                        f"Section writer failed: {result}"
                    )
                else:
                    output, eval_result = result
                    state.section_outputs.append(output)
                    state.section_evals.append(eval_result)

        return state

    async def _write_single_section(self, plan, gatsby_text):
        """Write a single section with eval retry.

        Uses return_best_on_failure so sections aren't dropped entirely
        when they fail minor checks. The writing eval (W-005 etc.) is
        the real quality gate for the complete essay.
        """
        return await run_with_retry(
            agent=self.agents.section_writer,
            eval_fn=self.evals.section,
            max_retries=MAX_RETRIES["section_writer"],
            langfuse=self.langfuse,
            agent_args=(plan,),
            eval_args=(plan, gatsby_text),
            return_best_on_failure=True,
        )

    async def _run_synthesis(self, state: PipelineState) -> PipelineState:
        """Combine sections into full essay."""
        # TODO: Implement synthesis
        if not state.section_outputs or state.essay_plan is None:
            return state

        with self.langfuse.span("synthesis"):
            try:
                output = await self.agents.synthesizer.run(
                    sections=state.section_outputs,
                    plan=state.essay_plan,
                )
                state.writing_output = output
            except Exception as e:
                state.errors.append(("synthesizer", e))
                state.needs_human_review = True
                state.human_review_reasons.append(f"Synthesis failed: {e}")

        return state

    async def _run_self_critique_cycle(self, state: PipelineState) -> PipelineState:
        """Internal critique loop (max 2 cycles) before external eval."""
        # TODO: Implement self-critique cycle
        if state.writing_output is None or state.essay_plan is None:
            return state

        with self.langfuse.span("self_critique"):
            for cycle in range(MAX_SELF_CRITIQUE_CYCLES):
                with self.langfuse.span(f"critique_cycle_{cycle}"):
                    try:
                        critique = await self.agents.self_critique.run(
                            writing=state.writing_output
                        )

                        if not critique.needs_revision:
                            logger.info(f"Self-critique passed on cycle {cycle + 1}")
                            break

                        # Revise with critique
                        logger.info(
                            f"Self-critique cycle {cycle + 1}: "
                            f"{critique.issue_count} issues"
                        )
                        state.writing_output = await self.agents.synthesizer.run(
                            sections=state.section_outputs,
                            plan=state.essay_plan,
                            critique=critique,
                        )
                    except Exception as e:
                        logger.warning(f"Self-critique error: {e}")
                        break

        return state

    async def _run_targeted_research(
        self, state: PipelineState, weak_themes: list[MetaphorTheme]
    ) -> PipelineState:
        """Feedback loop: get more quotes for weak themes, clear downstream state."""
        # TODO: Implement targeted research
        assert state.research_output is not None

        with self.langfuse.span("targeted_research"):
            request = TargetedSearchRequest(
                themes=weak_themes,
                existing_quotes=state.research_output.quotes,
            )

            try:
                additional = await self.agents.research.targeted_search(
                    gatsby_text=state.gatsby_text,
                    request=request,
                )

                # Merge new quotes into existing research
                state.research_output = merge_research(
                    state.research_output, additional
                )

                # Clear downstream state for re-run
                state.essay_plan = None
                state.section_outputs = []
                state.section_evals = []
                state.writing_output = None
                state.writing_eval = None

            except Exception as e:
                logger.warning(f"Targeted research failed: {e}")
                state.errors.append(("research_targeted", e))

        return state

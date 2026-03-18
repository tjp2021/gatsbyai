"""Entry point for GatsbyAI pipeline."""

import asyncio
import logging
import sys

from src.agents.planner import PlannerAgent
from src.agents.research import ResearchAgent
from src.agents.section_writer import SectionWriterAgent
from src.agents.self_critique import SelfCritiqueAgent
from src.agents.synthesizer import SynthesizerAgent
from src.agents.translator import TranslatorAgent
from src.config import LOG_LEVEL
from src.evals.planner_eval import eval_plan
from src.evals.research_eval import eval_research
from src.evals.section_eval import eval_section
from src.evals.translation_eval import eval_translation
from src.evals.writing_eval import eval_writing
from src.orchestrator.registry import AgentRegistry, EvalRegistry, Services
from src.orchestrator.runner import Orchestrator
from src.orchestrator.state import PipelineResult
from src.services.claude import ClaudeClient
from src.services.embeddings import EmbeddingService
from src.services.tracing import LangfuseTracer
from src.utils.io import load_gatsby_text, save_output

logger = logging.getLogger(__name__)


def setup_logging() -> None:
    """Configure logging for the pipeline."""
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def build_services() -> Services:
    """Construct external service clients."""
    claude = ClaudeClient()
    langfuse = LangfuseTracer()
    embeddings = EmbeddingService()
    return Services(claude=claude, langfuse=langfuse, embeddings=embeddings)


def build_agents(services: Services) -> AgentRegistry:
    """Construct all agent instances with shared services."""
    return AgentRegistry(
        research=ResearchAgent(services.claude, services.langfuse),
        planner=PlannerAgent(services.claude, services.langfuse),
        section_writer=SectionWriterAgent(services.claude, services.langfuse),
        synthesizer=SynthesizerAgent(services.claude, services.langfuse),
        self_critique=SelfCritiqueAgent(services.claude, services.langfuse),
        translator=TranslatorAgent(services.claude, services.langfuse),
    )


def build_evals() -> EvalRegistry:
    """Construct the eval function registry."""
    return EvalRegistry(
        research=eval_research,
        planner=eval_plan,
        section=eval_section,
        writing=eval_writing,
        translation=eval_translation,
    )


def print_result(result: PipelineResult) -> None:
    """Print pipeline result summary to stdout."""
    print("\n" + "=" * 60)
    print("GATSBYAI PIPELINE RESULT")
    print("=" * 60)
    print(f"Success: {result.success}")
    print(f"Needs human review: {result.needs_human_review}")
    print(f"Total retries: {result.total_retries}")
    print(f"Feedback loops used: {result.feedback_loops_used}")

    if result.human_review_reasons:
        print("\nHuman review reasons:")
        for reason in result.human_review_reasons:
            print(f"  - {reason}")

    if result.warnings:
        print(f"\nWarnings ({len(result.warnings)}):")
        for warning in result.warnings[:10]:
            print(f"  - {warning}")

    if result.errors:
        print(f"\nErrors ({len(result.errors)}):")
        for agent, error in result.errors:
            print(f"  - [{agent}] {error}")

    if result.english_essay:
        word_count = len(result.english_essay.split())
        print(f"\nEssay: {word_count} words")

    if result.english_summary:
        summary_words = len(result.english_summary.split())
        print(f"Summary: {summary_words} words")

    print(f"Spanish translation: {'Yes' if result.spanish_output else 'No'}")
    print(f"Mandarin translation: {'Yes' if result.mandarin_output else 'No'}")
    print("=" * 60)


async def main() -> None:
    """Run the full GatsbyAI pipeline."""
    setup_logging()

    logger.info("Loading Gatsby text...")
    gatsby_text = load_gatsby_text()
    logger.info(f"Loaded {len(gatsby_text)} characters")

    logger.info("Initializing services...")
    services = build_services()
    agents = build_agents(services)
    evals = build_evals()

    orchestrator = Orchestrator(
        agents=agents,
        evals=evals,
        services=services,
        langfuse=services.langfuse,
    )

    logger.info("Running pipeline...")
    result = await orchestrator.run_pipeline(gatsby_text)

    # Save outputs
    if result.english_essay:
        save_output(result.english_essay, "final", "essay_english")
    if result.english_summary:
        save_output(result.english_summary, "final", "summary_english")
    if result.spanish_output:
        save_output(result.spanish_output.essay_text, "final", "essay_spanish")
        save_output(result.spanish_output.summary, "final", "summary_spanish")
    if result.mandarin_output:
        save_output(result.mandarin_output.essay_text, "final", "essay_mandarin")
        save_output(result.mandarin_output.summary, "final", "summary_mandarin")

    print_result(result)

    if not result.success:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

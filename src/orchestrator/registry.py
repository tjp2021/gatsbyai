"""Registry containers for agents, evals, and services."""

from dataclasses import dataclass
from typing import Callable

from src.agents.planner import PlannerAgent
from src.agents.research import ResearchAgent
from src.agents.section_writer import SectionWriterAgent
from src.agents.self_critique import SelfCritiqueAgent
from src.agents.synthesizer import SynthesizerAgent
from src.agents.translator import TranslatorAgent
from src.models.eval_types import EvalResult
from src.models.planning import EssayPlan, EssayRequirements, SectionPlan
from src.models.research import ResearchOutput
from src.models.translation import TranslationOutput
from src.models.writing import SectionOutput, WritingOutput
from src.services.claude import ClaudeClient
from src.services.embeddings import EmbeddingService
from src.services.tracing import LangfuseTracer


@dataclass
class AgentRegistry:
    """Container for all agent instances."""

    research: ResearchAgent
    planner: PlannerAgent
    section_writer: SectionWriterAgent
    synthesizer: SynthesizerAgent
    self_critique: SelfCritiqueAgent
    translator: TranslatorAgent


@dataclass
class EvalRegistry:
    """Container for eval functions. All evals are stateless functions."""

    research: Callable[[ResearchOutput, str], EvalResult]
    planner: Callable[[EssayPlan, ResearchOutput, EssayRequirements], EvalResult]
    section: Callable[[SectionOutput, SectionPlan, str], EvalResult]
    writing: Callable[[WritingOutput, ResearchOutput, str], EvalResult]
    translation: Callable[[TranslationOutput, WritingOutput, str], EvalResult]


@dataclass
class Services:
    """Container for external service clients."""

    claude: ClaudeClient
    langfuse: LangfuseTracer
    embeddings: EmbeddingService

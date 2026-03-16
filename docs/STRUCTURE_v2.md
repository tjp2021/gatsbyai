# GatsbyAI - Project Structure

> **Last Updated:** January 20, 2025  
> **Status:** Final  
> **Owner:** Timothy Joo  
> **Related:** PRDv3_B3.md, EVALS_B3.md

---

## 1. Overview

This document defines the exact file and module structure for GatsbyAI. Every file, its purpose, and what it contains.

---

## 2. Root Structure

```
gatsbyai/
â”œâ”€â”€ src/                    # All source code
â”œâ”€â”€ tests/                  # All tests
â”œâ”€â”€ prompts/                # All prompt templates
â”œâ”€â”€ data/                   # Static data (Gatsby text, name maps)
â”œâ”€â”€ outputs/                # Generated outputs (gitignored except structure)
â”œâ”€â”€ docs/                   # Documentation (PRD, EVALS, STRUCTURE, etc.)
â”œâ”€â”€ scripts/                # Utility scripts (setup, run, etc.)
â”œâ”€â”€ .env.example            # Environment variable template
â”œâ”€â”€ .gitignore              # Git ignore rules
â”œâ”€â”€ pyproject.toml          # Project config, dependencies
â”œâ”€â”€ README.md               # Project overview
â””â”€â”€ Makefile                # Common commands
```

---

## 3. Source Code Structure (`src/`)

```
src/
â”œâ”€â”€ __init__.py
â”œâ”€â”€ main.py                 # Entry point - runs full pipeline
â”œâ”€â”€ config.py               # Configuration loading, constants
â”‚
â”œâ”€â”€ models/                 # Data structures (dataclasses)
â”‚   â”œâ”€â”€ __init__.py         # Exports all models
â”‚   â”œâ”€â”€ enums.py            # MetaphorTheme enum
â”‚   â”œâ”€â”€ research.py         # Quote, ResearchOutput, TargetedSearchRequest
â”‚   â”œâ”€â”€ planning.py         # SectionPlan, EssayPlan, EssayRequirements
â”‚   â”œâ”€â”€ writing.py          # SectionOutput, WritingOutput
â”‚   â”œâ”€â”€ critique.py         # CritiqueIssue, CritiqueOutput
â”‚   â”œâ”€â”€ translation.py      # TranslationOutput
â”‚   â”œâ”€â”€ eval_types.py       # Check, EvalResult, RetryFeedback
â”‚   â””â”€â”€ errors.py           # GatsbyAIError, AgentError, EvalError, APIError
â”‚
â”œâ”€â”€ agents/                 # Agent implementations
â”‚   â”œâ”€â”€ __init__.py         # Exports all agents
â”‚   â”œâ”€â”€ base.py             # BaseAgent abstract class
â”‚   â”œâ”€â”€ research.py         # ResearchAgent
â”‚   â”œâ”€â”€ planner.py          # PlannerAgent
â”‚   â”œâ”€â”€ section_writer.py   # SectionWriterAgent
â”‚   â”œâ”€â”€ synthesizer.py      # SynthesizerAgent
â”‚   â”œâ”€â”€ self_critique.py    # SelfCritiqueAgent
â”‚   â””â”€â”€ translator.py       # TranslatorAgent
â”‚
â”œâ”€â”€ evals/                  # Evaluation implementations
â”‚   â”œâ”€â”€ __init__.py         # Exports all evals
â”‚   â”œâ”€â”€ base.py             # BaseEval abstract class
â”‚   â”œâ”€â”€ research_eval.py    # R-001 through R-102
â”‚   â”œâ”€â”€ planner_eval.py     # P-001 through P-102
â”‚   â”œâ”€â”€ section_eval.py     # S-001 through S-102
â”‚   â”œâ”€â”€ writing_eval.py     # W-001 through W-103
â”‚   â”œâ”€â”€ translation_eval.py # T-001 through T-102
â”‚   â””â”€â”€ llm_judge.py        # LLM-as-judge rubric runners
â”‚
â”œâ”€â”€ orchestrator/           # Pipeline orchestration
â”‚   â”œâ”€â”€ __init__.py
â”‚   â”œâ”€â”€ state.py            # PipelineState dataclass
â”‚   â”œâ”€â”€ runner.py           # Orchestrator class with phase methods
â”‚   â”œâ”€â”€ retry.py            # run_with_retry() function
â”‚   â”œâ”€â”€ feedback_loop.py    # merge_research() helper
â”‚   â””â”€â”€ registry.py         # AgentRegistry, EvalRegistry, Services
â”‚
â”œâ”€â”€ services/               # External service integrations
â”‚   â”œâ”€â”€ __init__.py
â”‚   â”œâ”€â”€ claude.py           # ClaudeClient class (tool_use, back_translate)
â”‚   â”œâ”€â”€ langfuse.py         # LangfuseTracer class (context managers)
â”‚   â””â”€â”€ embeddings.py       # EmbeddingService for T-003
â”‚
â”œâ”€â”€ utils/                  # Utility functions
â”‚   â”œâ”€â”€ __init__.py
â”‚   â”œâ”€â”€ text.py             # normalize_for_matching, word_count, etc.
â”‚   â”œâ”€â”€ pdf.py              # PDF generation (weasyprint)
â”‚   â””â”€â”€ io.py               # File reading/writing helpers
â”‚
â””â”€â”€ pdf/                    # PDF generation
    â”œâ”€â”€ __init__.py
    â”œâ”€â”€ generator.py        # PDFGenerator class
    â”œâ”€â”€ styles.py           # CSS/styling constants
    â””â”€â”€ templates/          # HTML templates for PDF
        â”œâ”€â”€ essay.html
        â””â”€â”€ summary.html
```

---

## 4. Module Details

### 4.1 `src/models/`

Pure dataclasses. No logic, no imports from other src modules (except enums).

| File | Contents |
|------|----------|
| `enums.py` | `MetaphorTheme` enum (7 values) |
| `research.py` | `Quote`, `ResearchOutput`, `TargetedSearchRequest` |
| `planning.py` | `SectionPlan`, `EssayPlan`, `EssayRequirements` |
| `writing.py` | `SectionOutput`, `WritingOutput` |
| `critique.py` | `CritiqueIssue`, `CritiqueOutput` |
| `translation.py` | `TranslationOutput` |
| `eval_types.py` | `Check`, `EvalResult`, `RetryFeedback` |
| `errors.py` | `GatsbyAIError`, `AgentError`, `EvalError`, `APIError` |

#### 4.1.1 `models/errors.py` Contents

```python
class GatsbyAIError(Exception):
    """Base error for all GatsbyAI errors."""
    pass

class AgentError(GatsbyAIError):
    """Agent failed after max retries."""
    agent_name: str
    attempts: int
    last_error: str

class EvalError(GatsbyAIError):
    """Eval itself failed (API error, not content failure)."""
    eval_name: str
    reason: str

class APIError(GatsbyAIError):
    """External service failed."""
    service: str        # "claude", "langfuse", "embeddings"
    status_code: int | None
    message: str
    retryable: bool
```

#### 4.1.2 `models/planning.py` Key Additions

```python
@dataclass
class EssayRequirements:
    """Configuration for essay constraints. Passed to Planner."""
    total_word_min: int = 2500
    total_word_max: int = 3500
    page_target_min: int = 9
    page_target_max: int = 11
    summary_word_min: int = 180
    summary_word_max: int = 220
    section_defaults: dict[str, int] = field(default_factory=lambda: {
        "introduction": 400,
        "body": 500,
        "conclusion": 400
    })

@dataclass
class SectionPlan:
    section_id: str
    section_type: str           # "introduction", "body", "conclusion"
    title: str
    themes: list[MetaphorTheme]
    assigned_quotes: list[Quote]
    word_target: int
    requirements: str
    thesis: str                 # Propagated from EssayPlan for consistency
```

### 4.2 `src/agents/`

Each agent is a class with:
- `__init__(self, claude_client, langfuse)` - dependencies injected
- `async run(self, input, feedback=None) -> output` - main execution with optional retry feedback

| File | Class | Input Type | Output Type |
|------|-------|------------|-------------|
| `base.py` | `BaseAgent` (abstract) | â€” | â€” |
| `research.py` | `ResearchAgent` | `str` (gatsby_text) | `ResearchOutput` |
| `planner.py` | `PlannerAgent` | `ResearchOutput`, `EssayRequirements` | `EssayPlan` |
| `section_writer.py` | `SectionWriterAgent` | `SectionPlan` | `SectionOutput` |
| `synthesizer.py` | `SynthesizerAgent` | `list[SectionOutput]`, `EssayPlan`, `CritiqueOutput?` | `WritingOutput` |
| `self_critique.py` | `SelfCritiqueAgent` | `WritingOutput` | `CritiqueOutput` |
| `translator.py` | `TranslatorAgent` | `WritingOutput`, `str` (lang) | `TranslationOutput` |

#### 4.2.1 `agents/base.py` Key Methods

```python
class BaseAgent(ABC):
    def __init__(self, claude: ClaudeClient, langfuse: LangfuseTracer):
        self.claude = claude
        self.langfuse = langfuse
    
    @abstractmethod
    async def run(self, *args, feedback: list[RetryFeedback] | None = None):
        """Execute agent. Subclasses implement."""
        pass
    
    def _load_prompt(self, filename: str) -> str:
        """Load prompt template from prompts/ directory."""
        ...
    
    def _format_feedback(self, feedback: list[RetryFeedback]) -> str:
        """Format retry feedback for injection into prompt."""
        if not feedback:
            return ""
        
        lines = ["IMPORTANT - Your previous attempt failed these checks:"]
        for fb in feedback:
            lines.append(f"- [{fb.check_id}] {fb.check_name}")
            lines.append(f"  Problem: {fb.reason}")
            lines.append(f"  Fix: {fb.suggestion}")
        return "\n".join(lines)
```

#### 4.2.2 Agent Notes

- **SectionWriterAgent**: Single class, stateless. Same instance handles all sections. Differentiation comes from `SectionPlan` input.
- **SynthesizerAgent**: Single `run()` method accepts optional `CritiqueOutput`. If provided, builds revision prompt; otherwise builds initial prompt.
- **ResearchAgent**: Has additional `targeted_search()` method for feedback loop.

### 4.3 `src/evals/`

Each eval module contains:
- Individual check functions (e.g., `check_r001()`)
- Main eval function that runs all checks (e.g., `eval_research()`)

**All evals receive `gatsby_text` as explicit parameter** (no hidden state).

| File | Checks | Key Parameters |
|------|--------|----------------|
| `base.py` | `BaseEval` abstract class | â€” |
| `research_eval.py` | R-001 to R-005, R-101, R-102 | `output: ResearchOutput`, `gatsby_text: str` |
| `planner_eval.py` | P-001 to P-006, P-101, P-102 | `plan: EssayPlan` |
| `section_eval.py` | S-001 to S-004, S-101, S-102 | `output: SectionOutput`, `plan: SectionPlan`, `gatsby_text: str` |
| `writing_eval.py` | W-001 to W-009, W-101 to W-103 | `output: WritingOutput`, `research: ResearchOutput`, `gatsby_text: str` |
| `translation_eval.py` | T-001 to T-007, T-101, T-102 | `output: TranslationOutput`, `original: WritingOutput`, `lang: str` |
| `llm_judge.py` | Rubric-based LLM evaluation | Varies by rubric |

### 4.4 `src/orchestrator/`

| File | Contents |
|------|----------|
| `state.py` | `PipelineState` dataclass |
| `runner.py` | `Orchestrator` class with phase methods |
| `retry.py` | `run_with_retry()` function |
| `feedback_loop.py` | `merge_research()` helper |
| `registry.py` | `AgentRegistry`, `EvalRegistry`, `Services` containers |

#### 4.4.1 `orchestrator/state.py` Contents

```python
@dataclass
class PipelineState:
    """Mutable state object passed through pipeline phases."""
    
    # â”€â”€â”€ Input â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    gatsby_text: str
    requirements: EssayRequirements
    
    # â”€â”€â”€ Phase Outputs (populated as pipeline progresses) â”€â”€â”€â”€
    research_output: ResearchOutput | None = None
    essay_plan: EssayPlan | None = None
    section_outputs: list[SectionOutput] = field(default_factory=list)
    writing_output: WritingOutput | None = None
    spanish_output: TranslationOutput | None = None
    mandarin_output: TranslationOutput | None = None
    
    # â”€â”€â”€ Eval Results â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    research_eval: EvalResult | None = None
    planner_eval: EvalResult | None = None
    section_evals: list[EvalResult] = field(default_factory=list)
    writing_eval: EvalResult | None = None
    translation_evals: dict[str, EvalResult] = field(default_factory=dict)
    
    # â”€â”€â”€ Tracking â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    feedback_loops_used: int = 0
    retries_by_agent: dict[str, int] = field(default_factory=dict)
    errors: list[tuple[str, Exception]] = field(default_factory=list)
    
    # â”€â”€â”€ Human Review â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    needs_human_review: bool = False
    human_review_reasons: list[str] = field(default_factory=list)
```

#### 4.4.2 `orchestrator/runner.py` Structure

The Orchestrator uses **phase-based architecture** with explicit phase methods:

```python
class Orchestrator:
    """
    Pipeline coordinator. Delegates to phase methods.
    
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
        langfuse: LangfuseTracer
    ):
        self.agents = agents
        self.evals = evals
        self.services = services
        self.langfuse = langfuse
    
    # â”€â”€â”€ Top-Level Entry Point â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    
    async def run_pipeline(self, gatsby_text: str, requirements: EssayRequirements | None = None) -> PipelineResult:
        """Main entry point. Coordinates all phases."""
        ...
    
    # â”€â”€â”€ Phase Methods â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    
    async def _run_research_phase(self, state: PipelineState) -> PipelineState:
        """Phase 1: Extract quotes from source text."""
        ...
    
    async def _run_writing_phase(self, state: PipelineState) -> PipelineState:
        """Phase 2: Plan, write, synthesize, critique, evaluate. Contains feedback loop."""
        ...
    
    async def _run_translation_phase(self, state: PipelineState) -> PipelineState:
        """Phase 3: Translate to Spanish and Mandarin in parallel."""
        ...
    
    # â”€â”€â”€ Sub-Phase Methods (called within _run_writing_phase) â”€
    
    async def _run_planning(self, state: PipelineState) -> PipelineState:
        """Create essay plan from research."""
        ...
    
    async def _run_sections_parallel(self, state: PipelineState) -> PipelineState:
        """Run all section writers concurrently via asyncio.gather."""
        ...
    
    async def _run_synthesis(self, state: PipelineState) -> PipelineState:
        """Combine sections into full essay."""
        ...
    
    async def _run_self_critique_cycle(self, state: PipelineState) -> PipelineState:
        """Internal critique loop (max 2 cycles) before external eval."""
        ...
    
    async def _run_targeted_research(self, state: PipelineState, weak_themes: list[MetaphorTheme]) -> PipelineState:
        """Feedback loop: get more quotes for weak themes, clear downstream state."""
        ...
```

#### 4.4.3 `orchestrator/registry.py` Contents

```python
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
    planner: Callable[[EssayPlan], EvalResult]
    section: Callable[[SectionOutput, SectionPlan, str], EvalResult]
    writing: Callable[[WritingOutput, ResearchOutput, str], EvalResult]
    translation: Callable[[TranslationOutput, WritingOutput, str], EvalResult]

@dataclass
class Services:
    """Container for external service clients."""
    claude: ClaudeClient
    langfuse: LangfuseTracer
    embeddings: EmbeddingService
```

#### 4.4.4 `orchestrator/retry.py` Contents

```python
async def run_with_retry(
    agent: BaseAgent,
    input: Any,
    eval_fn: Callable[[Any], EvalResult],
    max_retries: int,
    langfuse: LangfuseTracer
) -> tuple[Any, EvalResult]:
    """
    Run agent with eval-based retry loop.
    
    1. Call agent.run(input)
    2. Evaluate output
    3. If critical checks fail and retries remain, build feedback and retry
    4. Return (output, eval_result) - even if failed after max retries
    """
    feedback_history: list[RetryFeedback] = []
    
    for attempt in range(max_retries + 1):
        with langfuse.span(f"attempt_{attempt}"):
            output = await agent.run(input, feedback=feedback_history or None)
            eval_result = eval_fn(output)
            
            if eval_result.all_critical_passed:
                return output, eval_result
            
            # Build feedback for next attempt
            for check in eval_result.failed_critical_checks:
                feedback_history.append(RetryFeedback(
                    check_id=check.id,
                    check_name=check.name,
                    reason=check.reasoning,
                    suggestion=check.suggestion
                ))
    
    # Max retries exceeded - return best effort
    return output, eval_result
```

### 4.5 `src/services/`

Thin wrappers around external services. Handle auth, retries, error formatting.

| File | Contents |
|------|----------|
| `claude.py` | `ClaudeClient` class with `call_with_schema()`, `back_translate()` |
| `langfuse.py` | `LangfuseTracer` class with context manager methods |
| `embeddings.py` | `EmbeddingService` class wrapping sentence-transformers |

#### 4.5.1 `services/claude.py` Key Methods

```python
class ClaudeClient:
    MAIN_MODEL = "claude-3-5-sonnet-20241022"
    VERIFICATION_MODEL = "claude-3-haiku-20240307"
    
    async def call_with_schema(
        self,
        prompt: str,
        output_schema: type[BaseModel],
        tool_name: str
    ) -> BaseModel:
        """
        Call Claude with tool_use to get structured output.
        Uses tool_choice to force schema compliance.
        """
        ...
    
    async def back_translate(self, text: str, source_lang: str) -> str:
        """
        Back-translate for verification. Uses cheaper Haiku model.
        """
        ...
```

#### 4.5.2 `services/langfuse.py` Key Methods

```python
class LangfuseTracer:
    """Wrapper for Langfuse with context manager pattern."""
    
    @contextmanager
    def trace(self, name: str, metadata: dict | None = None):
        """Start a new trace (top-level)."""
        ...
    
    @contextmanager
    def span(self, name: str, metadata: dict | None = None):
        """Create a span under current trace. Handles errors."""
        ...
```

### 4.6 `src/utils/`

Pure functions. No side effects. No external service calls.

| File | Functions |
|------|-----------|
| `text.py` | `normalize_for_matching()`, `word_count()`, `extract_quotes_from_essay()` |
| `pdf.py` | `generate_pdf()`, `estimate_page_count()` |
| `io.py` | `load_gatsby_text()`, `save_output()` |

### 4.7 `src/config.py` Contents

```python
from dataclasses import dataclass

# â”€â”€â”€ Pipeline Limits â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
MAX_FEEDBACK_LOOPS = 2
MAX_SELF_CRITIQUE_CYCLES = 2

# â”€â”€â”€ Retry Limits by Agent â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
MAX_RETRIES = {
    "research": 3,
    "planner": 2,
    "section_writer": 2,
    "synthesizer": 2,
    "translator": 3,
}

# â”€â”€â”€ PDF Configuration â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
@dataclass(frozen=True)
class PDFConfig:
    page_size: str = "Letter"
    margin_inches: float = 1.0
    font_family: str = "Times New Roman"
    font_size_pt: int = 12
    line_spacing: float = 2.0
    paragraph_indent_inches: float = 0.5
    text_align: str = "justify"

PDF_CONFIG = PDFConfig()
```

---

## 5. Test Structure (`tests/`)

```
tests/
â”œâ”€â”€ __init__.py
â”œâ”€â”€ conftest.py             # Pytest fixtures (gatsby_text, mock_claude, etc.)
â”‚
â”œâ”€â”€ unit/                   # Unit tests (no external calls)
â”‚   â”œâ”€â”€ __init__.py
â”‚   â”œâ”€â”€ test_models.py      # Dataclass validation
â”‚   â”œâ”€â”€ test_text_utils.py  # normalize_for_matching, word_count
â”‚   â”œâ”€â”€ test_research_eval.py
â”‚   â”œâ”€â”€ test_planner_eval.py
â”‚   â”œâ”€â”€ test_section_eval.py
â”‚   â”œâ”€â”€ test_writing_eval.py
â”‚   â””â”€â”€ test_translation_eval.py
â”‚
â”œâ”€â”€ integration/            # Integration tests (mock Claude)
â”‚   â”œâ”€â”€ __init__.py
â”‚   â”œâ”€â”€ test_research_agent.py
â”‚   â”œâ”€â”€ test_planner_agent.py
â”‚   â”œâ”€â”€ test_section_writer.py
â”‚   â”œâ”€â”€ test_synthesizer.py
â”‚   â”œâ”€â”€ test_self_critique.py
â”‚   â”œâ”€â”€ test_translator.py
â”‚   â”œâ”€â”€ test_retry.py
â”‚   â””â”€â”€ test_orchestrator.py
â”‚
â””â”€â”€ e2e/                    # End-to-end tests (real Claude, costs $)
    â”œâ”€â”€ __init__.py
    â””â”€â”€ test_full_pipeline.py
```

---

## 6. Prompts Structure (`prompts/`)

All prompts are separate files. Loaded at runtime. Easy to iterate without code changes.

**Note:** Retry feedback is injected by agent code, not templated in prompt files.

```
prompts/
â”œâ”€â”€ research/
â”‚   â”œâ”€â”€ extract_quotes.txt          # Main research prompt
â”‚   â””â”€â”€ targeted_search.txt         # Feedback loop prompt
â”‚
â”œâ”€â”€ planning/
â”‚   â””â”€â”€ create_plan.txt             # Essay planning prompt
â”‚
â”œâ”€â”€ writing/
â”‚   â”œâ”€â”€ section_intro.txt           # Introduction section
â”‚   â”œâ”€â”€ section_body.txt            # Body section (parameterized)
â”‚   â”œâ”€â”€ section_conclusion.txt      # Conclusion section
â”‚   â”œâ”€â”€ synthesize.txt              # Combine sections
â”‚   â””â”€â”€ generate_summary.txt        # 200-word summary
â”‚
â”œâ”€â”€ critique/
â”‚   â””â”€â”€ self_critique.txt           # Self-critique rubric
â”‚
â”œâ”€â”€ translation/
â”‚   â”œâ”€â”€ translate_spanish.txt       # Spanish translation
â”‚   â”œâ”€â”€ translate_mandarin.txt      # Mandarin translation
â”‚   â””â”€â”€ back_translate.txt          # Back-translation for verification
â”‚
â””â”€â”€ eval/
    â”œâ”€â”€ thesis_check.txt            # W-003 LLM judge
    â”œâ”€â”€ summary_check.txt           # W-008 LLM judge
    â”œâ”€â”€ structure_check.txt         # W-101 LLM judge
    â””â”€â”€ translation_check.txt       # T-004 LLM judge
```

---

## 7. Data Structure (`data/`)

```
data/
â”œâ”€â”€ gatsby.txt              # Full text of The Great Gatsby (Project Gutenberg)
â”œâ”€â”€ gatsby_chapters/        # Split by chapter for targeted search
â”‚   â”œâ”€â”€ chapter_1.txt
â”‚   â”œâ”€â”€ chapter_2.txt
â”‚   â”œâ”€â”€ ...
â”‚   â””â”€â”€ chapter_9.txt
â””â”€â”€ mandarin_names.json     # Character name transliteration map
```

### 7.1 `mandarin_names.json` Schema

```json
{
  "full_names": {
    "Jay Gatsby": "æ°Â·ç›–èŒ¨æ¯”",
    "Nick Carraway": "å°¼å…‹Â·å¡æ‹‰å¨",
    "Daisy Buchanan": "é»›è¥¿Â·å¸ƒåŽå—",
    "Tom Buchanan": "æ±¤å§†Â·å¸ƒåŽå—",
    "Jordan Baker": "ä¹”ä¸¹Â·è´å…‹",
    "Myrtle Wilson": "æ¡ƒé‡‘å¨˜Â·å¨å°”é€Š",
    "George Wilson": "ä¹”æ²»Â·å¨å°”é€Š",
    "Meyer Wolfsheim": "è¿ˆè€¶Â·æ²ƒå°”å¤«å±±å§†"
  },
  "short_names": {
    "Gatsby": "ç›–èŒ¨æ¯”",
    "Nick": "å°¼å…‹",
    "Daisy": "é»›è¥¿",
    "Tom": "æ±¤å§†",
    "Jordan": "ä¹”ä¸¹",
    "Myrtle": "æ¡ƒé‡‘å¨˜",
    "George": "ä¹”æ²»",
    "Wolfsheim": "æ²ƒå°”å¤«å±±å§†"
  },
  "author": {
    "Fitzgerald": "è²èŒ¨æ°æ‹‰å¾·"
  }
}
```

---

## 8. Outputs Structure (`outputs/`)

```
outputs/
â”œâ”€â”€ .gitkeep                # Keep folder in git
â”œâ”€â”€ research/               # Research agent outputs (for debugging)
â”‚   â””â”€â”€ quotes_YYYYMMDD_HHMMSS.json
â”œâ”€â”€ drafts/                 # Intermediate essay drafts
â”‚   â””â”€â”€ draft_YYYYMMDD_HHMMSS.md
â”œâ”€â”€ final/                  # Final deliverables
â”‚   â”œâ”€â”€ essay_english.pdf
â”‚   â”œâ”€â”€ summary_english.pdf
â”‚   â”œâ”€â”€ essay_spanish.pdf
â”‚   â”œâ”€â”€ summary_spanish.pdf
â”‚   â”œâ”€â”€ essay_mandarin.pdf
â”‚   â””â”€â”€ summary_mandarin.pdf
â””â”€â”€ traces/                 # Langfuse trace exports (optional)
    â””â”€â”€ trace_YYYYMMDD_HHMMSS.json
```

---

## 9. Config Files

### `.env.example`

```bash
# Required
ANTHROPIC_API_KEY=sk-ant-...

# Optional (for observability)
LANGFUSE_PUBLIC_KEY=pk-...
LANGFUSE_SECRET_KEY=sk-...
LANGFUSE_HOST=https://cloud.langfuse.com

# Optional (for testing)
MOCK_CLAUDE=false
LOG_LEVEL=INFO
```

### `pyproject.toml`

```toml
[project]
name = "gatsbyai"
version = "0.1.0"
description = "Multi-agent literary analysis system"
requires-python = ">=3.11"

dependencies = [
    "anthropic>=0.18.0",
    "langfuse>=2.0.0",
    "sentence-transformers>=2.2.0",
    "weasyprint>=60.0",
    "pydantic>=2.0.0",
    "python-dotenv>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "pytest-cov>=4.0.0",
    "ruff>=0.3.0",
    "mypy>=1.8.0",
]

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.mypy]
python_version = "3.11"
strict = true
```

### `Makefile`

```makefile
.PHONY: install test lint run clean

install:
	pip install -e ".[dev]"

test:
	pytest tests/unit -v

test-integration:
	pytest tests/integration -v

test-e2e:
	pytest tests/e2e -v --run-e2e

lint:
	ruff check src tests
	mypy src

run:
	python -m src.main

clean:
	rm -rf outputs/research/*
	rm -rf outputs/drafts/*
	rm -rf outputs/final/*
	rm -rf outputs/traces/*
```

---

## 10. Import Hierarchy

To prevent circular imports, modules follow this dependency order:

```
Level 0 (no internal deps):
  - src/models/enums.py
  - src/models/errors.py
  - src/config.py

Level 1 (depends on Level 0):
  - src/models/*.py (except enums, errors)
  - src/utils/*.py

Level 2 (depends on Level 0-1):
  - src/services/*.py

Level 3 (depends on Level 0-2):
  - src/evals/*.py
  - src/agents/*.py

Level 4 (depends on Level 0-3):
  - src/orchestrator/*.py

Level 5 (depends on all):
  - src/main.py
```

---

## 11. File Naming Conventions

| Type | Convention | Example |
|------|------------|---------|
| Python modules | `snake_case.py` | `section_writer.py` |
| Classes | `PascalCase` | `SectionWriterAgent` |
| Functions | `snake_case` | `run_with_retry` |
| Constants | `SCREAMING_SNAKE` | `MAX_RETRIES` |
| Prompt files | `snake_case.txt` | `extract_quotes.txt` |
| Output files | `type_YYYYMMDD_HHMMSS.ext` | `draft_20250120_143022.md` |

---

## 12. What Each File Does NOT Contain

To prevent scope creep:

| File | Does NOT contain |
|------|------------------|
| `models/*.py` | Business logic, API calls, file I/O |
| `agents/*.py` | Eval logic, direct Claude calls (uses ClaudeClient service) |
| `evals/*.py` | Retry logic, state management, hidden dependencies |
| `orchestrator/*.py` | Individual check implementations, prompt content |
| `services/*.py` | Business logic, eval logic |
| `utils/*.py` | Side effects, external service calls |
| `prompts/*.txt` | Template logic (feedback injection done in code) |

---

## 13. Key Architecture Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Orchestrator pattern | Phase-based with state object | Testable phases, clear data flow, debuggable |
| Parallel execution | `asyncio.gather` | Native Python, no framework overhead |
| Agent instances | Single instance per type, stateless | Differentiation via input, not instance |
| Eval data flow | Explicit parameter passing | No hidden state, pure functions, testable |
| Retry feedback | Code-based injection | Prompt files stay clean, feedback formatting testable |
| Claude responses | Tool use (function calling) | Schema-guaranteed output, no parsing fragility |
| Langfuse integration | Context managers | Explicit boundaries, handles errors, parallel-safe |
| Feedback loop re-entry | Full re-run from Planner | Simpler state, ensures coherence with new quotes |

---

*This document is the source of truth for project structure. Edit directly; do not create copies.*

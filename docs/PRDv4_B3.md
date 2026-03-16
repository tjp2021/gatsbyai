# GatsbyAI - Literary Analysis Multi-Agent System

> **Version:** v4 B3  
> **Last Updated:** January 20, 2025  
> **Status:** Final  
> **Owner:** Timothy Joo  
> **Purpose:** Treasury IT Specialist (AI) Application - Supplementary Materials  
> **Related:** STRUCTURE_v2.md, EVALS_B3.md

---

## Changelog from PRDv3_B3

| Section | Change |
|---------|--------|
| 3.2 | NEW: Orchestrator Control Flow - explicit phase methods, state machine |
| 3.3 | NEW: Writing Phase State Machine - explicit transitions |
| 5.2 | UPDATED: EssayRequirements dataclass - explicit configuration |
| 5.3 | UPDATED: SectionPlan includes thesis propagation |
| 5.4 | UPDATED: Synthesizer revision interface clarified |
| 6 | UPDATED: Evals receive gatsby_text as explicit parameter |
| NEW 7 | NEW: Error Handling Strategy |
| 8 | UPDATED: Feedback loop re-entry mechanics clarified |
| 14 | UPDATED: PDF config centralized in code |

---

## 1. Executive Summary

GatsbyAI is a multi-agent system that produces a scholarly literary analysis of metaphors in *The Great Gatsby*, complete with citations, executive summary, and translations into Spanish and Mandarin.

**Core value proposition:** Demonstrate expertise in building production-grade AI systems through a non-trivial multi-agent orchestration task with verifiable quality outputs.

**What this is NOT:** A prompt-engineering exercise. This is an architecture demonstration.

---

## 2. Requirements

### The Assignment (from USAJobs 26-TREAS-12868752-DH)

Treasury's IT Specialist (AI) position requires applicants to submit:

1. 10-page analysis of metaphors in *The Great Gatsby* with citations
2. 200-word executive summary
3. Spanish translation (essay + summary)
4. Mandarin translation (essay + summary)

---

## 3. Solution Overview

### 3.1 Pipeline

```
SOURCE TEXT â†’ RESEARCH â†’ PLAN â†’ WRITE SECTIONS â†’ SYNTHESIZE â†’ SELF-CRITIQUE â†’ EVALUATE â†’ TRANSLATE â†’ OUTPUT
                 â–²                                      â”‚
                 â”‚                                      â”‚
                 â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ [needs more quotes] â”€â”€â”€â”€â”€â”€â”€â”˜
```

### 3.2 Orchestrator Control Flow

The Orchestrator uses a **phase-based pipeline with state object** pattern. NOT one big async function.

**Pattern:** Each phase is a separate async method. State is passed through and returned. Parallel work uses `asyncio.gather`.

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚                     ORCHESTRATOR                                 â”‚
â”‚                                                                  â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”   â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”   â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”        â”‚
â”‚  â”‚ Phase Method â”‚ â†’ â”‚ Phase Method â”‚ â†’ â”‚ Phase Method â”‚        â”‚
â”‚  â”‚  _research   â”‚   â”‚   _writing   â”‚   â”‚ _translation â”‚        â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜   â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜   â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜        â”‚
â”‚         â”‚                  â”‚                  â”‚                 â”‚
â”‚         â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜                 â”‚
â”‚                            â–¼                                    â”‚
â”‚                   â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”                              â”‚
â”‚                   â”‚ PipelineStateâ”‚  â† Passed through & returned â”‚
â”‚                   â”‚   (mutable)  â”‚                              â”‚
â”‚                   â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜                              â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

**Orchestrator Class Structure:**

```python
class Orchestrator:
    def __init__(self, agents: AgentRegistry, evals: EvalRegistry, services: Services):
        ...
    
    async def run_pipeline(self, gatsby_text: str, requirements: EssayRequirements = None) -> PipelineResult:
        """Top-level entry. Delegates to phase methods."""
        state = PipelineState(gatsby_text=gatsby_text, requirements=requirements or EssayRequirements())
        
        state = await self._run_research_phase(state)
        state = await self._run_writing_phase(state)
        state = await self._run_translation_phase(state)
        
        return self._build_result(state)
    
    # Phase methods
    async def _run_research_phase(self, state: PipelineState) -> PipelineState: ...
    async def _run_writing_phase(self, state: PipelineState) -> PipelineState: ...
    async def _run_translation_phase(self, state: PipelineState) -> PipelineState: ...
    
    # Sub-phase methods
    async def _run_planning(self, state: PipelineState) -> PipelineState: ...
    async def _run_sections_parallel(self, state: PipelineState) -> PipelineState: ...
    async def _run_synthesis(self, state: PipelineState) -> PipelineState: ...
    async def _run_self_critique_cycle(self, state: PipelineState) -> PipelineState: ...
    async def _run_targeted_research(self, state: PipelineState, weak_themes: list) -> PipelineState: ...
```

**PipelineState Dataclass:**

```python
@dataclass
class PipelineState:
    """Mutable state object passed through pipeline phases."""
    # Input
    gatsby_text: str
    requirements: EssayRequirements
    
    # Phase outputs (populated as pipeline progresses)
    research_output: ResearchOutput | None = None
    essay_plan: EssayPlan | None = None
    section_outputs: list[SectionOutput] = field(default_factory=list)
    writing_output: WritingOutput | None = None
    spanish_output: TranslationOutput | None = None
    mandarin_output: TranslationOutput | None = None
    
    # Eval results
    research_eval: EvalResult | None = None
    section_evals: list[EvalResult] = field(default_factory=list)
    writing_eval: EvalResult | None = None
    translation_evals: dict[str, EvalResult] = field(default_factory=dict)
    
    # Tracking
    feedback_loops_used: int = 0
    retries_by_agent: dict[str, int] = field(default_factory=dict)
    errors: list[tuple[str, Exception]] = field(default_factory=list)
    needs_human_review: bool = False
    human_review_reasons: list[str] = field(default_factory=list)
```

### 3.3 Writing Phase State Machine

The writing phase contains the feedback loop. Here is the explicit state machine:

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚                          WRITING PHASE STATE MACHINE                         â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜

                              â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                              â”‚   PLANNER   â”‚
                              â””â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”˜
                                     â”‚
                                     â–¼
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â”‚  SECTION WRITERS (parallel)    â”‚
                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                     â”‚
                                     â–¼
                              â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                              â”‚ SYNTHESIZER â”‚
                              â””â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”˜
                                     â”‚
                                     â–¼
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â”‚     SELF-CRITIQUE CYCLE        â”‚
                    â”‚        (max 2 internal)        â”‚
                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                     â”‚
                      â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”´â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                      â”‚                             â”‚
                      â–¼                             â–¼
            â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”           â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
            â”‚ needs_revision  â”‚           â”‚     ready       â”‚
            â”‚                 â”‚           â”‚                 â”‚
            â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜           â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                     â”‚                             â”‚
                     â–¼                             â–¼
           Back to SYNTHESIZER             â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
           with critique feedback          â”‚ WRITING EVALâ”‚
                                           â””â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”˜
                                                  â”‚
                      â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                      â”‚                           â”‚                           â”‚
                      â–¼                           â–¼                           â–¼
            â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”         â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”         â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
            â”‚      PASS       â”‚         â”‚ NEEDS_MORE_     â”‚         â”‚    FAIL         â”‚
            â”‚                 â”‚         â”‚ EVIDENCE        â”‚         â”‚   (other)       â”‚
            â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜         â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜         â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                     â”‚                           â”‚                           â”‚
                     â”‚                   (if loop < MAX)                      â”‚
                     â”‚                           â”‚                           â”‚
                     â”‚                           â–¼                           â”‚
                     â”‚                  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”                  â”‚
                     â”‚                  â”‚    TARGETED     â”‚                  â”‚
                     â”‚                  â”‚    RESEARCH     â”‚                  â”‚
                     â”‚                  â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜                  â”‚
                     â”‚                           â”‚                           â”‚
                     â”‚                           â–¼                           â”‚
                     â”‚                  Clear downstream state               â”‚
                     â”‚                  (essay_plan, sections,               â”‚
                     â”‚                   writing_output = None)              â”‚
                     â”‚                           â”‚                           â”‚
                     â”‚                           â–¼                           â”‚
                     â”‚                  Back to PLANNER â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”‚
                     â”‚                           â†‘                        â”‚  â”‚
                     â”‚                           â”‚                        â”‚  â”‚
                     â”‚                   (full re-run from               â”‚  â”‚
                     â”‚                    Planner with enriched          â”‚  â”‚
                     â”‚                    research output)               â”‚  â”‚
                     â”‚                                                   â”‚  â”‚
                     â–¼                                                   â–¼  â–¼
            â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”                               â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
            â”‚  TRANSLATION    â”‚                               â”‚ HUMAN ESCALATIONâ”‚
            â”‚     PHASE       â”‚                               â”‚ needs_human_    â”‚
            â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜                               â”‚ review = True   â”‚
                                                              â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

**Key Design Decisions:**

| Decision | Rationale |
|----------|-----------|
| Feedback loop does FULL re-run from Planner | New quotes may affect multiple sections. Planner can redistribute optimally. Simpler state management. |
| Max 2 feedback loops | Bounded cost. If 2 loops don't fix it, human should review. |
| State cleared on feedback loop | Prevents stale data. Everything downstream regenerated. |
| Self-Critique is internal cycle | 2 quick revisions before expensive external eval. |

### 3.4 Architecture (Hierarchical Multi-Agent)

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚                              ORCHESTRATOR                                            â”‚
â”‚            (State management, routing, retry logic, observability)                   â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                      â”‚
                                      â–¼
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â”‚         RESEARCH AGENT          â”‚
                    â”‚   â€¢ Extract quotes by theme     â”‚
                    â”‚   â€¢ Verify against source       â”‚
                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                    â”‚
                                    â–¼
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â”‚         RESEARCH EVAL           â”‚â—„â”€â”€â”€â”€ retry (max 3)
                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                    â”‚ pass
                                    â–¼
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â”‚         PLANNER AGENT           â”‚
                    â”‚   â€¢ Create essay outline        â”‚
                    â”‚   â€¢ Assign themes to sections   â”‚
                    â”‚   â€¢ Define section requirements â”‚
                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                    â”‚
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â–¼               â–¼               â–¼
          â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â” â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â” â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
          â”‚   SECTION   â”‚ â”‚   SECTION   â”‚ â”‚   SECTION   â”‚
          â”‚  WRITER 1   â”‚ â”‚  WRITER 2   â”‚ â”‚  WRITER N   â”‚  â—„â”€â”€ PARALLEL
          â”‚  (Intro)    â”‚ â”‚  (Body 1)   â”‚ â”‚ (Conclusion)â”‚
          â””â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”˜ â””â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”˜ â””â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”˜
                 â”‚               â”‚               â”‚
                 â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                 â–¼
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â”‚       SYNTHESIZER AGENT         â”‚
                    â”‚   â€¢ Combine sections            â”‚
                    â”‚   â€¢ Ensure transitions          â”‚
                    â”‚   â€¢ Generate summary            â”‚
                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                    â”‚
                                    â–¼
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â”‚        SELF-CRITIQUE AGENT      â”‚
                    â”‚   â€¢ Review before eval          â”‚
                    â”‚   â€¢ Suggest improvements        â”‚
                    â”‚   â€¢ Request revisions           â”‚
                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                    â”‚
                                    â–¼
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â”‚          WRITING EVAL           â”‚
                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                    â”‚
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”´â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â–¼                               â–¼
          â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”             â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
          â”‚  "NEEDS MORE    â”‚             â”‚     "PASS"      â”‚
          â”‚   EVIDENCE"     â”‚             â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜
          â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜                      â”‚
                   â”‚                               â”‚
                   â–¼                               â”‚
          â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”                      â”‚
          â”‚ RESEARCH AGENT  â”‚                      â”‚
          â”‚ (targeted searchâ”‚                      â”‚
          â”‚  for theme X)   â”‚                      â”‚
          â””â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”˜                      â”‚
                   â”‚                               â”‚
                   â–¼                               â”‚
          Back to PLANNER                          â”‚
          (incorporate new quotes)                 â”‚
                                                   â”‚
                                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”´â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                                    â–¼                             â–¼
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â” â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â”‚    TRANSLATION AGENT        â”‚ â”‚    TRANSLATION AGENT        â”‚
                    â”‚        (Spanish)            â”‚ â”‚       (Mandarin)            â”‚
                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜ â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                    â”‚                               â”‚    PARALLEL
                                    â–¼                               â–¼
                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â” â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                    â”‚    TRANSLATION EVAL         â”‚ â”‚    TRANSLATION EVAL         â”‚
                    â”‚        (Spanish)            â”‚ â”‚       (Mandarin)            â”‚
                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜ â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                    â”‚                               â”‚
                                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                                                    â–¼
                                    â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
                                    â”‚         PDF GENERATOR           â”‚
                                    â”‚   â€¢ English essay + summary     â”‚
                                    â”‚   â€¢ Spanish essay + summary     â”‚
                                    â”‚   â€¢ Mandarin essay + summary    â”‚
                                    â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

### 3.5 Architecture Patterns Demonstrated

| Pattern | Where Used | Description |
|---------|------------|-------------|
| **Phase-based pipeline** | Orchestrator | Separate methods per phase, state object passed through |
| **Hierarchical agents** | Planner â†’ Section Writers â†’ Synthesizer | Manager delegates to specialists |
| **Parallel execution** | Section Writers, Translations | `asyncio.gather` for concurrent tasks |
| **Inter-agent feedback** | Writing Eval â†’ Research Agent | Agents request work from each other |
| **Self-reflection** | Self-Critique Agent | Agent reviews own output before eval |
| **Generator-critic loops** | All Eval stages | Output verification with retry |
| **Explicit state machine** | Writing Phase | Clear transitions, bounded loops |
| **Human-in-the-loop** | After max retries | Escalation for unresolvable issues |
| **Observability** | Langfuse tracing | Every decision traced |

### 3.6 Feedback Loops

| Loop | Trigger | Action | Max Iterations |
|------|---------|--------|----------------|
| Research retry | Failed R-001 through R-005 | Research Agent tries again with feedback | 3 |
| Section retry | Section fails quality check | Section Writer rewrites | 2 |
| Self-critique revision | Critique identifies issues | Synthesizer revises | 2 |
| Writing â†’ Research | "Needs more evidence on theme X" | Targeted quote search, **full re-run from Planner** | 2 |
| Translation retry | Failed T-001 through T-007 | Translation Agent tries again | 3 |
| Human escalation | Max retries exceeded | Human reviews and guides | 1 |

---

## 4. Deliverables

### To Treasury (Exact Requirements)

| Deliverable | Format | Specs |
|-------------|--------|-------|
| Literary Analysis | PDF | 10 pages, 2500-3500 words, MLA citations |
| Executive Summary | PDF | 180-220 words |
| Spanish Translation | PDF | Full essay + summary |
| Mandarin Translation | PDF | Full essay + summary |

**That's it. No extras.**

### System Artifacts (For Tim's Portfolio)

| Artifact | Purpose |
|----------|---------|
| `PRDv4_B3.md` | This document - requirements and architecture |
| `EVALS_B3.md` | Evaluation framework, rubrics, check definitions |
| `STRUCTURE_v2.md` | File and module structure |
| `src/` | Clean Python code |
| `outputs/` | Generated deliverables |

---

## 5. Agents

### 5.1 Research Agent

**Responsibility:** Extract and organize relevant quotes from *The Great Gatsby*

**Input:**
- Full text of *The Great Gatsby*
- List of target metaphor themes
- (Optional) Targeted search request from Writing Eval

**Output:**
```python
class MetaphorTheme(str, Enum):
    GREEN_LIGHT = "green_light"
    ECKLEBURG_EYES = "eckleburg_eyes"
    VALLEY_OF_ASHES = "valley_of_ashes"
    EAST_WEST_EGG = "east_west_egg"
    GATSBYS_PARTIES = "gatsbys_parties"
    WEATHER = "weather"
    COLORS = "colors"

@dataclass
class Quote:
    text: str           # The exact quote
    chapter: int        # Chapter number (1-9)
    context: str        # What's happening in the scene
    theme: MetaphorTheme  # Which metaphor theme this supports

@dataclass
class ResearchOutput:
    quotes: list[Quote]
    themes_covered: set[MetaphorTheme]
```

**Targeted Search Mode:**

When triggered by Writing Eval's "needs more evidence" signal:
```python
@dataclass
class TargetedSearchRequest:
    theme: MetaphorTheme
    current_quote_count: int
    weakness_description: str  # e.g., "Needs quotes showing green light as unattainable"
```

**Minimum Requirements:**
- 5 quotes per theme minimum (35+ total)
- Every quote must exist verbatim in source text (after normalization)
- Each quote must include chapter reference for citation

---

### 5.2 Planner Agent

**Responsibility:** Create essay outline and assign work to Section Writers

**Input:**
- Research output (quotes organized by theme)
- Essay requirements (explicit configuration - see below)

**NEW: EssayRequirements Dataclass**

Previously implicit in PRD prose. Now explicit configuration passed to Planner:

```python
@dataclass(frozen=True)
class EssayRequirements:
    """Explicit configuration for essay constraints. Passed to Planner."""
    total_word_min: int = 2500
    total_word_max: int = 3500
    page_target_min: int = 9
    page_target_max: int = 11
    summary_word_min: int = 180
    summary_word_max: int = 220
    min_citations: int = 10
    min_quotes_per_theme: int = 5
    
    # Section-level targets
    section_targets: dict[str, int] = field(default_factory=lambda: {
        "introduction": 400,
        "body_1": 500,
        "body_2": 500,
        "body_3": 500,
        "body_4": 500,
        "conclusion": 400,
    })
```

**Output:**

```python
@dataclass
class SectionPlan:
    section_id: str           # "intro", "body_1", "body_2", etc.
    section_type: str         # "introduction", "body", "conclusion"
    title: str                # Section heading
    themes: list[MetaphorTheme]  # Themes to cover
    assigned_quotes: list[Quote]  # Quotes to use
    word_target: int          # Target word count
    requirements: str         # Specific instructions for this section
    thesis: str               # ADDED: Thesis propagated for consistency

@dataclass
class EssayPlan:
    thesis: str               # Main argument
    sections: list[SectionPlan]
    total_word_target: int
```

**Why thesis is in SectionPlan:**

Section Writers run in parallel. Without the thesis, they can't tie their section's argument back to the central claim. This is **context propagation** - downstream agents need sufficient context to maintain coherence with upstream decisions.

**Essay Structure:**
1. **Introduction** (~400 words) - Hook, context, thesis
2. **Body Section 1** (~500 words) - Green Light + American Dream
3. **Body Section 2** (~500 words) - Eckleburg Eyes + Valley of Ashes  
4. **Body Section 3** (~500 words) - East/West Egg + Parties
5. **Body Section 4** (~500 words) - Weather + Colors
6. **Conclusion** (~400 words) - Synthesis, significance

---

### 5.3 Section Writer Agent(s)

**Responsibility:** Write individual essay sections according to plan

**Input:**
- Section plan (themes, quotes, requirements, **thesis**)
- (Optional) Retry feedback from eval

**Output:**
```python
@dataclass
class SectionOutput:
    section_id: str
    content: str              # Written section
    quotes_used: list[Quote]  # Which quotes were incorporated
    word_count: int
    citations: list[str]      # MLA format citations used
```

**Runs in parallel** - All section writers execute concurrently via `asyncio.gather`.

**Single class, dynamic dispatch:**
- One `SectionWriterAgent` class
- Stateless - all differentiation comes from `SectionPlan`
- 6 tasks created dynamically from `essay_plan.sections`

---

### 5.4 Synthesizer Agent

**Responsibility:** Combine sections into coherent essay and generate summary

**Input:**
- All section outputs
- Essay plan (for reference)
- (Optional) Revision context from Self-Critique

**Output:**
```python
@dataclass
class WritingOutput:
    essay: str                # Full combined essay
    summary: str              # 180-220 word executive summary
    thesis: str               # Thesis statement (extracted)
    citations: list[Citation] # All citations
    word_count: int
    page_estimate: int        # Based on formatting specs
```

**Revision Interface:**

Single `run()` method with optional revision context (NOT separate `run()` and `revise()` methods):

```python
class SynthesizerAgent(BaseAgent):
    async def run(
        self,
        section_outputs: list[SectionOutput],
        essay_plan: EssayPlan,
        revision_context: CritiqueOutput | None = None  # Optional
    ) -> WritingOutput:
        """
        Combine sections into essay.
        If revision_context provided, incorporate critique feedback.
        """
        if revision_context:
            prompt = self._build_revision_prompt(section_outputs, essay_plan, revision_context)
        else:
            prompt = self._build_initial_prompt(section_outputs, essay_plan)
        
        return await self._call_claude_with_schema(prompt, WritingOutput, "submit_essay")
```

**Why single method:** Same output type regardless of revision. Revision is just a prompt variation. Avoids method proliferation.

**Tasks:**
- Combine sections in order
- Add/smooth transitions between sections
- Ensure consistent voice throughout
- Generate 180-220 word summary capturing main argument

---

### 5.5 Self-Critique Agent

**Responsibility:** Review essay before external eval, suggest improvements

**Input:**
- Complete essay from Synthesizer
- Essay plan (to check against intentions)
- Research output (to check quote usage)

**Output:**
```python
@dataclass
class CritiqueIssue:
    severity: str             # "critical", "minor"
    location: str             # Which section
    issue: str                # What's wrong
    suggestion: str           # How to fix

@dataclass
class CritiqueOutput:
    overall_assessment: str   # "ready" or "needs_revision"
    critical_issues: list[CritiqueIssue]
    minor_issues: list[CritiqueIssue]
    suggestions: list[str]
```

**Critique Checklist:**
- Does thesis appear clearly in introduction?
- Does each body section have claim â†’ evidence â†’ analysis?
- Are transitions smooth?
- Is academic tone consistent?
- Are all quotes properly cited?
- Does conclusion synthesize (not just repeat)?

**Cycle:** If `overall_assessment == "needs_revision"`, Synthesizer revises. Max 2 internal cycles before passing to Writing Eval.

---

### 5.6 Translation Agent

**Responsibility:** Translate essay and summary into target language

**Input:**
- Final English essay
- Final English summary
- Target language ("spanish" or "mandarin")

**Output:**
```python
@dataclass
class TranslationOutput:
    translated_essay: str
    translated_summary: str
    back_translation: str     # For verification (generated by back_translate)
```

**Back-Translation:**

Uses Claude Haiku (cheaper model) for verification:

```python
class ClaudeClient:
    MAIN_MODEL = "claude-3-5-sonnet-20241022"
    VERIFICATION_MODEL = "claude-3-haiku-20240307"  # Cheaper for verification
    
    async def back_translate(self, text: str, source_lang: str) -> str:
        """Back-translate for T-003 verification. Uses cheaper model."""
        ...
```

**Name Handling:**

Spanish - Keep English names:
- Jay Gatsby â†’ Jay Gatsby
- Nick Carraway â†’ Nick Carraway

Mandarin - Use standard transliterations (from `data/mandarin_names.json`):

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

## 6. Evaluation Framework

> **Full details in EVALS_B3.md** â€” This section is a summary.

### Philosophy

> **Binary checks, not scores.** Every eval returns PASS or FAIL with specific reasoning.

> **Critical vs non-critical.** All critical checks must pass. Non-critical failures generate warnings.

> **Eval-driven development.** Build evals first, then iterate agents until they pass.

> **Explicit parameter passing.** Evals receive `gatsby_text` as explicit parameter (not hidden state).

### 6.1 Eval Function Signatures

All evals receive what they need as explicit parameters:

```python
# Evals are pure functions - input â†’ output, no hidden state

def eval_research(output: ResearchOutput, gatsby_text: str) -> EvalResult:
    """Requires source text for quote verification (R-001)."""
    ...

def eval_section(output: SectionOutput, plan: SectionPlan, gatsby_text: str) -> EvalResult:
    """Requires plan for assignment check, source for quote verification."""
    ...

def eval_writing(output: WritingOutput, research: ResearchOutput, gatsby_text: str) -> EvalResult:
    """Requires research for quote sourcing check, source for verification."""
    ...

def eval_translation(output: TranslationOutput, english: WritingOutput, lang: str) -> EvalResult:
    """Requires English original for comparison."""
    ...
```

**Why explicit:** Testable (pass mock text), no hidden dependencies, clear function contracts.

### 6.2 Research Eval (6 checks, 5 critical)

| Check | Critical | Description |
|-------|----------|-------------|
| R-001 | âœ“ | All quotes exist verbatim in source |
| R-002 | âœ“ | Covers all 7 themes |
| R-003 | âœ“ | Minimum 5 quotes per theme |
| R-004 | âœ“ | Minimum 35 total quotes |
| R-005 | âœ“ | Each quote has chapter reference |
| R-101 | | Context is accurate |

### 6.3 Writing Eval (12 checks, 9 critical)

| Check | Critical | Description |
|-------|----------|-------------|
| W-001 | âœ“ | Essay 2500-3500 words |
| W-001b | âœ“ | Essay 9-11 pages (PDF) |
| W-002 | âœ“ | Summary 180-220 words |
| W-003 | âœ“ | Has clear thesis statement |
| W-004 | âœ“ | Has 10+ citations |
| W-005 | âœ“ | All quoted text verified in source |
| W-006 | âœ“ | Uses quotes from research output |
| W-007 | âœ“ | No hallucinated quotes |
| W-008 | âœ“ | Summary captures main argument |
| W-009 | âœ“ | **Themes have sufficient evidence** (triggers feedback loop) |
| W-101 | | Coherent structure |
| W-102 | | Academic tone |

**W-009 triggers inter-agent feedback:**
```python
if not check_w009.passed:
    weak_themes = check_w009.weak_themes  # e.g., [MetaphorTheme.WEATHER, MetaphorTheme.COLORS]
    return EvalResult(
        status="NEEDS_MORE_EVIDENCE",
        weak_themes=weak_themes,
        # Orchestrator routes back to Research Agent for targeted search
        # Then FULL RE-RUN from Planner with enriched research
    )
```

### 6.4 Self-Critique Eval (Internal, no formal checks)

Self-Critique Agent uses its own rubric. If it identifies issues:
1. Returns revision requests to Synthesizer
2. Synthesizer revises (with `revision_context` parameter)
3. Self-Critique reviews again (max 2 cycles)
4. Then passes to Writing Eval

### 6.5 Translation Eval (9 checks, 7 critical)

| Check | Critical | Description |
|-------|----------|-------------|
| T-001 | âœ“ | No untranslated English (>5 words) |
| T-002 | âœ“ | Citations preserved |
| T-003 | âœ“ | Back-translation similarity > 0.85 |
| T-004 | âœ“ | LLM confirms meaning preserved |
| T-005 | âœ“ | Character names consistent |
| T-006 | âœ“ | Names preserved/transliterated correctly |
| T-007 | âœ“ | Correct target language |
| T-101 | | Word count within 20% |
| T-102 | | Literary terms preserved |

---

## 7. Error Handling Strategy (NEW)

### 7.1 Error Types

```python
# src/models/errors.py

class GatsbyAIError(Exception):
    """Base error for all GatsbyAI errors."""
    pass

class AgentError(GatsbyAIError):
    """Agent failed after max retries."""
    def __init__(self, agent_name: str, attempts: int, last_error: str):
        self.agent_name = agent_name
        self.attempts = attempts
        self.last_error = last_error
        super().__init__(f"{agent_name} failed after {attempts} attempts: {last_error}")

class EvalError(GatsbyAIError):
    """Eval itself failed (API error, not content failure)."""
    def __init__(self, eval_name: str, reason: str):
        self.eval_name = eval_name
        self.reason = reason
        super().__init__(f"Eval {eval_name} error: {reason}")

class APIError(GatsbyAIError):
    """External service failed."""
    def __init__(self, service: str, status_code: int | None, message: str, retryable: bool):
        self.service = service
        self.status_code = status_code
        self.retryable = retryable
        super().__init__(f"{service} error ({status_code}): {message}")
```

### 7.2 Recovery Strategy

| Error Type | Detection | Recovery |
|------------|-----------|----------|
| Claude timeout | `asyncio.TimeoutError` | Retry with exponential backoff, max 3 attempts |
| Claude rate limit | HTTP 429 | Wait `Retry-After` header seconds, retry |
| Claude overloaded | HTTP 529 | Wait 30s, retry max 2 |
| Malformed tool response | Missing `tool_use` block | Retry (tool_use should work, likely transient) |
| Agent max retries exceeded | `AgentError` raised | Log, set `needs_human_review=True`, continue pipeline |
| Embedding service down | Connection error on T-003 | Skip T-003, rely on T-004 (LLM check) only, add warning |
| Critical eval fails after retries | `eval_result.all_critical_passed == False` | Stop phase, surface to human |

### 7.3 Retry Implementation

```python
# src/orchestrator/retry.py

async def run_with_retry(
    agent: BaseAgent,
    input: Any,
    eval_fn: Callable[[Any], EvalResult],
    max_retries: int,
    langfuse: LangfuseTracer
) -> tuple[Any, EvalResult]:
    """
    Run agent, evaluate, retry with feedback if needed.
    Returns (output, eval_result) on success.
    Raises AgentError after max_retries.
    """
    feedback: list[RetryFeedback] = []
    
    for attempt in range(max_retries + 1):
        with langfuse.span(f"attempt_{attempt}"):
            try:
                # Run agent (with feedback if retry)
                if feedback:
                    output = await agent.run_with_feedback(input, feedback)
                else:
                    output = await agent.run(input)
                
                # Evaluate
                eval_result = eval_fn(output)
                
                if eval_result.all_critical_passed:
                    return output, eval_result
                
                # Build feedback for next attempt
                feedback = [
                    RetryFeedback(
                        check_id=check.id,
                        check_name=check.name,
                        reason=check.reason,
                        suggestion=check.suggestion
                    )
                    for check in eval_result.failed_critical_checks
                ]
                
            except APIError as e:
                if e.retryable and attempt < max_retries:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                    continue
                raise
    
    raise AgentError(
        agent_name=agent.__class__.__name__,
        attempts=max_retries + 1,
        last_error=f"Failed checks: {[c.id for c in eval_result.failed_critical_checks]}"
    )
```

### 7.4 Feedback Injection

Feedback is formatted in Python code (not Jinja templates) and appended to prompts:

```python
# src/agents/base.py

class BaseAgent:
    def _format_feedback(self, feedback: list[RetryFeedback]) -> str:
        """Format retry feedback for injection into prompt."""
        if not feedback:
            return ""
        
        lines = [
            "",
            "=" * 60,
            "IMPORTANT: Your previous attempt failed these checks.",
            "You MUST fix them in this attempt:",
            "=" * 60,
        ]
        for fb in feedback:
            lines.append(f"")
            lines.append(f"[{fb.check_id}] {fb.check_name}")
            lines.append(f"  Problem: {fb.reason}")
            lines.append(f"  Required fix: {fb.suggestion}")
        
        lines.append("")
        lines.append("=" * 60)
        return "\n".join(lines)
```

**Why in code:** Prompt files stay clean. Feedback formatting is testable Python. Different agents can customize if needed.

---

## 8. Observability

### 8.1 Langfuse Integration Pattern

Using **context managers** (not decorators) for explicit span boundaries:

```python
# src/services/langfuse_tracer.py

class LangfuseTracer:
    def __init__(self):
        self.client = Langfuse()
        self._trace_stack: list = []
    
    @contextmanager
    def trace(self, name: str, metadata: dict | None = None):
        """Start a new trace (top-level)."""
        trace = self.client.trace(name=name, metadata=metadata or {})
        self._trace_stack.append(trace)
        try:
            yield trace
        finally:
            trace.update(status="completed")
            self._trace_stack.pop()
    
    @contextmanager
    def span(self, name: str, metadata: dict | None = None):
        """Create a span under current trace."""
        parent = self._trace_stack[-1] if self._trace_stack else None
        span = parent.span(name=name, metadata=metadata or {}) if parent else self.client.span(name=name)
        try:
            yield span
        except Exception as e:
            span.update(status="error", metadata={"error": str(e)})
            raise
        finally:
            span.end()
```

**Why context managers:**
- Explicit span boundaries visible in code
- Can set input/output dynamically
- Handles exceptions properly
- Parallel spans work naturally

### 8.2 Orchestrator Tracing

```python
async def run_pipeline(self, gatsby_text: str, requirements: EssayRequirements = None) -> PipelineResult:
    with self.langfuse.trace("gatsby_analysis") as trace:
        state = PipelineState(gatsby_text=gatsby_text, requirements=requirements or EssayRequirements())
        
        state = await self._run_research_phase(state)
        state = await self._run_writing_phase(state)
        state = await self._run_translation_phase(state)
        
        return self._build_result(state)

async def _run_research_phase(self, state: PipelineState) -> PipelineState:
    with self.langfuse.span("research_phase"):
        output, eval_result = await run_with_retry(...)
        ...
```

### 8.3 What Gets Traced

| Event | Data Captured |
|-------|---------------|
| Agent call | Input, output, model, tokens, latency |
| Eval | Check name, passed/failed, reasoning |
| Retry | Attempt number, feedback given |
| Feedback loop | Which agent requested, what was requested |
| Human review | Checkpoint, decision, edits made |
| Error | Error type, message, recovery action |

---

## 9. Human-in-the-Loop Checkpoints

| Checkpoint | When | What Human Reviews |
|------------|------|-------------------|
| Post-research | After Research Agent completes | Quote selection, theme coverage |
| Post-plan | After Planner Agent completes | Essay outline, thesis |
| Post-draft | After Synthesizer first pass | Full essay draft |
| Post-critique | After Self-Critique | Critique findings, proposed revisions |
| Post-eval-failure | When any critical eval fails | Whether to retry, edit, or override |
| Pre-translation | Before Translation Agent runs | Final English text approval |
| Final review | Before submission | All deliverables |

**Philosophy:** Agent does the work, human approves at key milestones.

---

## 10. Tech Stack

| Component | Technology | Rationale |
|-----------|------------|-----------|
| Language | Python 3.11+ | Industry standard for AI/ML |
| LLM | Claude 3.5 Sonnet | Best at analysis/writing |
| Verification LLM | Claude 3 Haiku | Cheaper for back-translation |
| Orchestration | Pure Python + asyncio | Full control, parallel execution |
| Structured Output | Tool Use (function calling) | Reliable schema enforcement |
| Observability | Langfuse | Open source, easy integration |
| Output format | weasyprint | PDF generation |
| Translation verification | sentence-transformers | Embedding similarity |

### Why Not LangGraph/CrewAI?

- Full control over routing logic (especially feedback loops)
- 7 agents is manageable without framework overhead
- Pure Python is more impressive in portfolio (shows fundamentals)
- Demonstrates async/parallel patterns explicitly
- State machine is explicit, not hidden in framework

### Claude Response Parsing

Using **Tool Use** (not JSON prompting):

```python
response = await claude.messages.create(
    model="claude-3-5-sonnet-20241022",
    tools=[{
        "name": "submit_research",
        "input_schema": ResearchOutput.model_json_schema()
    }],
    tool_choice={"type": "tool", "name": "submit_research"},
    messages=[...]
)
# Response is structured, parse tool_use block
```

**Why tool use:** Structured output guaranteed by API. No parsing fragility. Anthropic's recommended approach.

---

## 11. Success Metrics

### Output Quality

| Metric | Target |
|--------|--------|
| All critical evals pass | 100% |
| Essay word count | 2500-3500 |
| Essay page count | 9-11 pages |
| Summary word count | 180-220 |
| Research quotes | 35+ (5+ per theme) |
| Unique citations in essay | 10+ |
| Translation similarity score | > 0.85 |

### System Performance

| Metric | Target |
|--------|--------|
| End-to-end pipeline time | < 15 minutes |
| Total API cost | < $10 |
| Retry rate | < 30% of agent calls |
| Feedback loop triggers | < 2 per run |

---

## 12. Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Hallucinated quotes | High | Critical | Verify every quote against source text (R-001, W-005, W-007) |
| Translation loses meaning | Medium | High | Dual verification: embedding (T-003) + LLM (T-004) |
| Essay lacks coherent thesis | Medium | High | Planner defines thesis; Self-Critique checks; thesis propagated to all Section Writers |
| Feedback loop cycles forever | Low | Medium | Max 2 feedback loops before human escalation |
| Sections don't fit together | Medium | Medium | Synthesizer smooths transitions; Self-Critique checks |
| Exceeds page limit | Medium | Medium | Word count checks, Planner assigns targets via EssayRequirements |
| API costs spike from retries | Low | Low | Max retry limits, cost tracking |
| Claude API failure | Low | High | Exponential backoff, graceful degradation |
| Embedding service failure | Low | Medium | Skip T-003, rely on T-004 only |

---

## 13. Timeline

| Phase | Focus | Duration |
|-------|-------|----------|
| Phase 0 | PRD + EVALS finalization | 2 hours |
| Phase 1 | Build agents (Research, Planner, Writers) | 8 hours |
| Phase 2 | Build agents (Synthesizer, Self-Critique, Translation) | 6 hours |
| Phase 3 | Build evals + orchestrator | 6 hours |
| Phase 4 | Integration, testing, iteration | 6 hours |
| Phase 5 | Human review, final PDFs | 4 hours |

**Total: ~32 hours over 3 days**

---

## 14. Resolved Decisions

| Decision | Resolution |
|----------|------------|
| Citation format | MLA: `(Chapter X)` or `(Fitzgerald, Chapter X)` |
| PDF specs | Centralized in `src/config.py` as `PDFConfig` dataclass |
| Word count range | 2500-3500 words AND 9-11 pages |
| Quote normalization | Unicode â†’ ASCII, collapse whitespace |
| Theme identifiers | Python Enum (MetaphorTheme) |
| Back-translation service | Claude Haiku (cheaper than Sonnet) |
| Mandarin names | JSON file at `data/mandarin_names.json` |
| Architecture | B3: Hierarchical (Planner-Executor) + Inter-agent feedback + Self-reflection |
| Orchestrator pattern | Phase-based pipeline with state object |
| Feedback loop re-entry | Full re-run from Planner (not partial patch) |
| Eval parameter passing | Explicit (gatsby_text passed, not stored in registry) |
| Claude response parsing | Tool Use (not JSON prompting) |
| Langfuse integration | Context managers (not decorators) |
| Synthesizer revision | Single `run()` method with optional `revision_context` |
| Section Writer instantiation | Single class, dynamic task dispatch |

---

## 15. PDF Specifications

Centralized in code as frozen dataclass:

```python
# src/config.py

@dataclass(frozen=True)
class PDFConfig:
    """PDF formatting specifications. Single source of truth."""
    page_size: str = "Letter"           # 8.5" x 11"
    margin_inches: float = 1.0          # All sides
    font_family: str = "Times New Roman"
    font_size_pt: int = 12
    line_spacing: float = 2.0           # Double
    text_align: str = "justify"
    paragraph_indent_inches: float = 0.5  # First line
    page_number_position: str = "bottom_center"

PDF_CONFIG = PDFConfig()  # Singleton instance
```

**Why centralized:** Previously defined only in PRD prose. Now single source of truth in code. `pdf/generator.py` and `pdf/styles.py` import from here.

---

## 16. Open Questions

| Question | Status | Notes |
|----------|--------|-------|
| Include architecture doc with Treasury submission? | Pending | Will ask POC |
| Separate PDFs or combined? | Pending | Default: separate |

---

## 17. Agent Count Summary

| Agent | Count | Runs In |
|-------|-------|---------|
| Research Agent | 1 | Sequential (may re-run for feedback) |
| Planner Agent | 1 | Sequential |
| Section Writer Agent | 6 | **Parallel** |
| Synthesizer Agent | 1 | Sequential |
| Self-Critique Agent | 1 | Sequential |
| Translation Agent | 2 | **Parallel** (Spanish + Mandarin) |

**Total: 12 agent instances, 7 unique agent types**

---

## Appendix A: Source Text

*The Great Gatsby* by F. Scott Fitzgerald (1925)

- Public domain text available from Project Gutenberg
- ~47,000 words
- 9 chapters

---

## Appendix B: Quote Normalization

```python
def normalize_for_matching(text: str) -> str:
    """Normalize text for quote matching."""
    # Normalize unicode quotes to ASCII
    text = text.replace('"', '"').replace('"', '"')
    text = text.replace(''', "'").replace(''', "'")
    text = text.replace('â€”', '--').replace('â€“', '-')
    # Collapse whitespace
    text = ' '.join(text.split())
    return text
```

---

## Appendix C: PipelineState Full Definition

```python
@dataclass
class PipelineState:
    """Mutable state object passed through pipeline phases."""
    
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    # INPUT
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    gatsby_text: str
    requirements: EssayRequirements
    
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    # PHASE OUTPUTS (populated as pipeline progresses)
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    research_output: ResearchOutput | None = None
    essay_plan: EssayPlan | None = None
    section_outputs: list[SectionOutput] = field(default_factory=list)
    writing_output: WritingOutput | None = None
    spanish_output: TranslationOutput | None = None
    mandarin_output: TranslationOutput | None = None
    
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    # EVAL RESULTS
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    research_eval: EvalResult | None = None
    section_evals: list[EvalResult] = field(default_factory=list)
    writing_eval: EvalResult | None = None
    translation_evals: dict[str, EvalResult] = field(default_factory=dict)
    
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    # TRACKING
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    feedback_loops_used: int = 0
    retries_by_agent: dict[str, int] = field(default_factory=dict)
    errors: list[tuple[str, Exception]] = field(default_factory=list)
    needs_human_review: bool = False
    human_review_reasons: list[str] = field(default_factory=list)
```

---

## Appendix D: Writing Phase State Transitions

| From State | Condition | To State |
|------------|-----------|----------|
| PLANNER | always | SECTION_WRITERS |
| SECTION_WRITERS | all complete | SYNTHESIZER |
| SECTION_WRITERS | any fails max retries | HUMAN_ESCALATION |
| SYNTHESIZER | always | SELF_CRITIQUE |
| SELF_CRITIQUE | needs_revision AND cycles < 2 | SYNTHESIZER |
| SELF_CRITIQUE | ready OR cycles >= 2 | WRITING_EVAL |
| WRITING_EVAL | all_critical_passed | TRANSLATION_PHASE |
| WRITING_EVAL | NEEDS_MORE_EVIDENCE AND loops < 2 | TARGETED_RESEARCH |
| WRITING_EVAL | FAIL (other) AND loops < 2 | PLANNER (with feedback) |
| WRITING_EVAL | any failure AND loops >= 2 | HUMAN_ESCALATION |
| TARGETED_RESEARCH | always | PLANNER (clear downstream state) |
| HUMAN_ESCALATION | human approves | Continue from failure point |
| HUMAN_ESCALATION | human rejects | END |

---

*This PRD is the source of truth. Edit this file directly; do not create copies.*


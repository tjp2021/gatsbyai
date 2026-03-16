# GatsbyAI - Evaluation Framework

> **Version:** v2  
> **Last Updated:** January 20, 2025  
> **Status:** Final  
> **Owner:** Timothy Joo  
> **Related:** PRDv4_B3.md, STRUCTURE_v2.md

---

## Changelog from EVALS_B3 v1

| Section | Change |
|---------|--------|
| 1 | ADDED: Explicit parameter passing principle |
| NEW 9 | ADDED: Error Handling section (error types, recovery, retry implementation) |
| 10 | RENAMED: Was Section 9 "Heuristic Fallbacks" - now includes relationship to error handling |
| 11 | RENUMBERED: Observability (was Section 10) |
| 12 | RENUMBERED: Success Criteria (was Section 11) |

---

## 1. Philosophy

### Eval-Driven Development

Following 2025 industry best practices (Anthropic, AWS, LangChain):

> "Build evals to define planned capabilities BEFORE agents can fulfill them, then iterate until the agent performs well." â€” Anthropic (Jan 2026)

> "Similar to test-driven development (TDD): eval scenario fails (test is red), make changes until agent passes (test is green)." â€” AWS DevOps Agent Team (Jan 2026)

### Core Principles

1. **Binary checks, not scores** â€” Every eval returns PASS or FAIL with reasoning
2. **Critical vs non-critical** â€” All critical checks must pass; non-critical failures generate warnings
3. **Deterministic where possible** â€” Use string match, regex, word count before LLM-as-judge
4. **Specific feedback on failure** â€” Tell the agent exactly what failed and how to fix it
5. **Human-in-the-loop after max retries** â€” Don't silently accept failures
6. **Inter-agent feedback** â€” Evals can trigger work requests to other agents
7. **Explicit parameter passing** â€” Evals receive `gatsby_text` as explicit parameter (not hidden state)

### Eval Function Signatures

All evals are pure functions with explicit dependencies:

```python
# Every eval receives what it needs - no hidden state

def eval_research(output: ResearchOutput, gatsby_text: str) -> EvalResult:
    """Requires source text for quote verification (R-001)."""
    ...

def eval_plan(output: EssayPlan, research: ResearchOutput, requirements: EssayRequirements) -> EvalResult:
    """Requires research for quote assignment check, requirements for word targets."""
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

---

## 2. Research Agent Evals

### 2.1 Critical Checks

| Check ID | Check | Method | Pass Criteria |
|----------|-------|--------|---------------|
| `R-001` | All quotes exist in source | String match | Every `quote.text` found verbatim in Gatsby text (after normalization) |
| `R-002` | Covers all 7 themes | Checklist | Each theme has â‰¥1 quote assigned |
| `R-003` | Minimum 5 quotes per theme | Count | `count(quotes where theme=X) >= 5` for all themes |
| `R-004` | Minimum 35 total quotes | Count | `len(quotes) >= 35` |
| `R-005` | Each quote has chapter reference | Regex | `quote.chapter` is integer 1-9 |

### 2.2 Non-Critical Checks

| Check ID | Check | Method | Pass Criteria |
|----------|-------|--------|---------------|
| `R-101` | Context is accurate | LLM verification | LLM confirms context matches what happens in that scene |
| `R-102` | Quotes are substantive | LLM judgment | Quotes are â‰¥10 words, not just "the green light" |

### 2.3 Quote Normalization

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

def quote_exists_in_source(quote: str, source: str) -> bool:
    """Check if quote exists in source text after normalization."""
    normalized_quote = normalize_for_matching(quote)
    normalized_source = normalize_for_matching(source)
    return normalized_quote in normalized_source
```

### 2.4 Implementation

```python
from enum import Enum

class MetaphorTheme(str, Enum):
    GREEN_LIGHT = "green_light"
    ECKLEBURG_EYES = "eckleburg_eyes"
    VALLEY_OF_ASHES = "valley_of_ashes"
    EAST_WEST_EGG = "east_west_egg"
    GATSBYS_PARTIES = "gatsbys_parties"
    WEATHER = "weather"
    COLORS = "colors"

def eval_research(research_output: ResearchOutput, gatsby_text: str) -> EvalResult:
    checks = []
    normalized_source = normalize_for_matching(gatsby_text)
    
    # R-001: All quotes exist in source
    for quote in research_output.quotes:
        normalized_quote = normalize_for_matching(quote.text)
        exists = normalized_quote in normalized_source
        checks.append(Check(
            id="R-001",
            name="Quote exists in source",
            passed=exists,
            critical=True,
            reasoning=f"'{quote.text[:50]}...' {'found' if exists else 'NOT FOUND'} in source",
            suggestion="Remove this quote or find the exact wording from the text"
        ))
    
    # R-002: Covers all 7 themes
    themes_found = set(q.theme for q in research_output.quotes)
    required_themes = set(MetaphorTheme)
    missing_themes = required_themes - themes_found
    checks.append(Check(
        id="R-002",
        name="Covers all 7 themes",
        passed=len(missing_themes) == 0,
        critical=True,
        reasoning=f"Missing themes: {missing_themes}" if missing_themes else "All themes covered",
        suggestion=f"Add quotes for: {', '.join(t.value for t in missing_themes)}"
    ))
    
    # R-003: Minimum 5 quotes per theme
    for theme in required_themes:
        count = len([q for q in research_output.quotes if q.theme == theme])
        checks.append(Check(
            id="R-003",
            name=f"Min 5 quotes for {theme.value}",
            passed=count >= 5,
            critical=True,
            reasoning=f"{theme.value}: {count}/5 quotes",
            suggestion=f"Add {5 - count} more quotes for {theme.value}"
        ))
    
    # R-004: Minimum 35 total quotes
    total = len(research_output.quotes)
    checks.append(Check(
        id="R-004",
        name="Minimum 35 total quotes",
        passed=total >= 35,
        critical=True,
        reasoning=f"Total quotes: {total}/35",
        suggestion=f"Add {35 - total} more quotes"
    ))
    
    # R-005: Each quote has chapter reference
    for quote in research_output.quotes:
        has_chapter = isinstance(quote.chapter, int) and 1 <= quote.chapter <= 9
        checks.append(Check(
            id="R-005",
            name="Has chapter reference",
            passed=has_chapter,
            critical=True,
            reasoning=f"Chapter: {quote.chapter}",
            suggestion="Add chapter number (1-9) for this quote"
        ))
    
    return EvalResult(checks=checks)
```

---

## 3. Planner Agent Evals

### 3.1 Critical Checks

| Check ID | Check | Method | Pass Criteria |
|----------|-------|--------|---------------|
| `P-001` | Has thesis statement | String check | `essay_plan.thesis` is non-empty and >20 words |
| `P-002` | Has introduction section | Checklist | One section with `section_type == "introduction"` |
| `P-003` | Has conclusion section | Checklist | One section with `section_type == "conclusion"` |
| `P-004` | All themes assigned | Checklist | Each theme appears in at least one section |
| `P-005` | Word targets sum to range | Math | `2500 <= sum(section.word_target) <= 3500` |
| `P-006` | Each section has quotes | Check | Each section has â‰¥2 assigned quotes |

### 3.2 Non-Critical Checks

| Check ID | Check | Method | Pass Criteria |
|----------|-------|--------|---------------|
| `P-101` | Balanced section lengths | Math | No section >40% of total word target |
| `P-102` | Logical theme grouping | LLM judgment | Related themes grouped together |

---

## 4. Section Writer Evals

### 4.1 Critical Checks

| Check ID | Check | Method | Pass Criteria |
|----------|-------|--------|---------------|
| `S-001` | Word count within 20% of target | Math | `0.8 * target <= actual <= 1.2 * target` |
| `S-002` | Uses assigned quotes | Cross-reference | All assigned quotes appear in section |
| `S-003` | No hallucinated quotes | Source verification | All quotes in section exist in Gatsby text |
| `S-004` | Has citations | Regex | At least one `(Chapter X)` citation |

### 4.2 Non-Critical Checks

| Check ID | Check | Method | Pass Criteria |
|----------|-------|--------|---------------|
| `S-101` | Follows claim-evidence-analysis | LLM judgment | Section has clear structure |
| `S-102` | Academic tone | LLM judgment | Third person, present tense |

---

## 5. Self-Critique Agent

### 5.1 Purpose

The Self-Critique Agent reviews the essay BEFORE external eval, catching issues early and requesting revisions from the Synthesizer.

### 5.2 Critique Rubric

```
RUBRIC FOR SELF-CRITIQUE

You are reviewing an academic essay before final evaluation.

Check for these issues:

CRITICAL ISSUES (must fix):
1. Thesis not clear in introduction
2. Body sections lack evidence (quotes)
3. Sections don't connect to thesis
4. Conclusion only summarizes (doesn't synthesize)
5. Missing citations for quotes
6. Tone shifts (informal language)

MINOR ISSUES (should fix if possible):
1. Abrupt transitions between sections
2. Quote not analyzed after being presented
3. Repetitive phrasing
4. Section imbalance (one much longer/shorter)

RESPOND WITH:
{
  "overall_assessment": "ready" | "needs_revision",
  "critical_issues": [
    {"location": "introduction", "issue": "...", "suggestion": "..."}
  ],
  "minor_issues": [
    {"location": "body_2", "issue": "...", "suggestion": "..."}
  ]
}
```

### 5.3 Self-Critique Cycle

Max 2 internal cycles before passing to Writing Eval.

---

## 6. Writing Evals

### 6.1 Critical Checks

| Check ID | Check | Method | Pass Criteria |
|----------|-------|--------|---------------|
| `W-001` | Essay word count | Count | 2500-3500 words |
| `W-001b` | Essay page count | PDF check | 9-11 pages |
| `W-002` | Summary word count | Count | 180-220 words |
| `W-003` | Has thesis | LLM check | Clear thesis in introduction |
| `W-004` | Citation count | Regex | 10+ `(Chapter X)` citations |
| `W-005` | Quotes verified | String match | All quoted text found in source |
| `W-006` | Uses research quotes | Cross-ref | Uses quotes from ResearchOutput |
| `W-007` | No hallucinated quotes | Source check | No quotes outside research output that don't exist in source |
| `W-008` | Summary captures argument | LLM check | Summary reflects essay's thesis and main points |
| `W-009` | Themes have evidence | Count per theme | Each theme in essay has â‰¥2 supporting quotes |

### 6.2 Non-Critical Checks

| Check ID | Check | Method | Pass Criteria |
|----------|-------|--------|---------------|
| `W-101` | Coherent structure | LLM judgment | Logical flow, clear organization |
| `W-102` | Academic tone | LLM judgment | Consistent formal register |
| `W-103` | Good transitions | LLM judgment | Smooth connections between sections |

### 6.3 W-009 Triggers Feedback Loop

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

---

## 7. Translation Evals

### 7.1 Critical Checks

| Check ID | Check | Method | Pass Criteria |
|----------|-------|--------|---------------|
| `T-001` | No untranslated English | Regex | No English words >5 chars (except names) |
| `T-002` | Citations preserved | Regex | All `(Chapter X)` citations present |
| `T-003` | Back-translation similarity | Embeddings | Similarity score > 0.85 |
| `T-004` | Meaning preserved | LLM comparison | LLM confirms translation accurate |
| `T-005` | Names consistent | Check | Same name always translated same way |
| `T-006` | Names not semantically translated | Check | "Gatsby" not translated as "Great Man" |
| `T-007` | Correct target language | Detection | Output is in target language |

### 7.2 Non-Critical Checks

| Check ID | Check | Method | Pass Criteria |
|----------|-------|--------|---------------|
| `T-101` | Word count within range | Math | Within 20% of English |
| `T-102` | Literary terms preserved | LLM check | "metaphor", "symbolism" translated correctly |

### 7.3 Back-Translation Implementation

```python
async def check_t003(translation: str, original: str, lang: str) -> Check:
    """T-003: Back-translation embedding similarity."""
    
    # Back-translate using cheaper Haiku model
    back_translated = await claude_client.back_translate(translation, lang)
    
    # Get embeddings
    original_embedding = embedding_service.encode(original)
    back_embedding = embedding_service.encode(back_translated)
    
    # Calculate cosine similarity
    similarity = cosine_similarity(original_embedding, back_embedding)
    
    return Check(
        id="T-003",
        name="Back-translation similarity",
        passed=similarity >= 0.85,
        critical=True,
        reasoning=f"Similarity: {similarity:.3f} (threshold: 0.85)",
        suggestion="Review translation for meaning drift"
    )
```

---

## 8. Retry Logic

### 8.1 Retry Flow

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ Agent runs  â”‚
â””â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”˜
       â”‚
       â–¼
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ Eval runs   â”‚
â””â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”˜
       â”‚
       â”œâ”€â”€ PASS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â–¶ Continue pipeline
       â”‚
       â””â”€â”€ FAIL
            â”‚
            â”œâ”€â”€ attempt < max_retries
            â”‚       â”‚
            â”‚       â–¼
            â”‚   â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
            â”‚   â”‚ Format feedback from     â”‚
            â”‚   â”‚ failed checks            â”‚
            â”‚   â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
            â”‚               â”‚
            â”‚               â–¼
            â”‚   â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
            â”‚   â”‚ Agent runs again with    â”‚
            â”‚   â”‚ feedback injected        â”‚
            â”‚   â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
            â”‚               â”‚
            â”‚               â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â–¶ Back to Eval
            â”‚
            â””â”€â”€ attempt >= max_retries
                    â”‚
                    â–¼
            â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
            â”‚ HUMAN ESCALATION         â”‚
            â”‚ needs_human_review=True  â”‚
            â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

### 8.2 Feedback Injection

Feedback is formatted in Python code and appended to the agent's prompt:

```python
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

### 8.3 Max Retries by Agent

| Agent | Max Retries | Rationale |
|-------|-------------|-----------|
| Research | 3 | Quote extraction is error-prone |
| Planner | 2 | Structure issues usually clear |
| Section Writer | 2 | Per-section, so bounded |
| Synthesizer | 2 | Revisions from self-critique count separately |
| Translation | 3 | Language nuances need iteration |

---

## 9. Error Handling (NEW)

### 9.1 Error Types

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

### 9.2 Error vs Eval Failure

**Important distinction:**

| Type | Example | Handling |
|------|---------|----------|
| **Eval failure** | R-001 fails (quote not found) | Retry with feedback |
| **Eval error** | Claude API timeout during LLM-as-judge | Fallback to heuristic or retry API call |
| **Agent error** | Agent hits max retries | Human escalation |
| **API error** | Claude rate limited | Wait and retry with backoff |

### 9.3 Recovery Strategy

| Error Type | Detection | Recovery |
|------------|-----------|----------|
| Claude timeout | `asyncio.TimeoutError` | Retry with exponential backoff, max 3 attempts |
| Claude rate limit | HTTP 429 | Wait `Retry-After` header seconds, retry |
| Claude overloaded | HTTP 529 | Wait 30s, retry max 2 |
| Malformed tool response | Missing `tool_use` block | Retry (tool_use should work, likely transient) |
| Agent max retries exceeded | `AgentError` raised | Log, set `needs_human_review=True`, continue pipeline if possible |
| Embedding service down | Connection error on T-003 | Skip T-003, rely on T-004 (LLM check) only, add warning |
| Critical eval fails after retries | `eval_result.all_critical_passed == False` | Human escalation |

### 9.4 Retry Implementation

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
    last_eval_result = None
    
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
                last_eval_result = eval_result
                
                if eval_result.all_critical_passed:
                    return output, eval_result
                
                # Build feedback for next attempt
                feedback = [
                    RetryFeedback(
                        check_id=check.id,
                        check_name=check.name,
                        reason=check.reasoning,
                        suggestion=check.suggestion
                    )
                    for check in eval_result.failed_critical_checks
                ]
                
            except APIError as e:
                if e.retryable and attempt < max_retries:
                    wait_time = 2 ** attempt  # Exponential backoff
                    await asyncio.sleep(wait_time)
                    continue
                raise
    
    # Max retries exceeded
    raise AgentError(
        agent_name=agent.__class__.__name__,
        attempts=max_retries + 1,
        last_error=f"Failed checks: {[c.id for c in last_eval_result.failed_critical_checks]}"
    )
```

### 9.5 Graceful Degradation

When non-critical services fail, the pipeline continues with reduced capability:

| Service Failure | Degraded Behavior |
|-----------------|-------------------|
| Embedding service (T-003) | Skip T-003, rely on T-004 (LLM meaning check) |
| LLM-as-judge (W-003, W-008) | Fall back to heuristic checks (Section 10) |
| Langfuse | Continue without tracing, log to file instead |

### 9.6 Human Escalation

When escalation is triggered:

1. **Set flag:** `state.needs_human_review = True`
2. **Record reason:** `state.human_review_reasons.append("...")`
3. **Continue if possible:** Other phases may still work
4. **Surface at end:** Final result includes all escalation reasons

```python
@dataclass
class PipelineResult:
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
```

---

## 10. Heuristic Fallbacks

When LLM-as-judge fails (API error, timeout, etc.), fall back to deterministic checks:

### Research Heuristics
- All string match checks (R-001, R-005) work without LLM
- Count checks (R-002, R-003, R-004) work without LLM
- Skip R-101, R-102 (non-critical anyway)

### Planner Heuristics
- All checks (P-001 through P-006) are deterministic â€” no LLM needed

### Section Writer Heuristics
- S-001, S-002, S-003, S-004 are deterministic
- Skip S-101, S-102 (non-critical)

### Writing Heuristics
- Word count checks (W-001, W-001b, W-002) work without LLM
- Citation count (W-004) works without LLM
- Quote verification (W-005, W-006, W-007) works without LLM
- Theme evidence (W-009) works without LLM
- **For thesis (W-003):** Check if intro contains "thesis:", "argue", "demonstrates", "reveals" â€” imperfect but better than nothing
- **For summary (W-008):** Check if summary contains key thesis words â€” imperfect fallback

### Translation Heuristics
- Language detection (T-001, T-007) works without LLM
- Citation regex (T-002) works without LLM
- Embedding similarity (T-003) works without LLM (uses sentence-transformers, not Claude)
- Name consistency (T-005) works without LLM
- **Skip T-004** (LLM comparison) â€” rely on T-003 embedding similarity

### Fallback Implementation

```python
def eval_writing_with_fallback(
    output: WritingOutput, 
    research: ResearchOutput, 
    gatsby_text: str,
    use_llm: bool = True
) -> EvalResult:
    """Run writing eval with optional LLM fallback."""
    
    checks = []
    
    # Deterministic checks always run
    checks.extend(check_word_counts(output))  # W-001, W-001b, W-002
    checks.extend(check_citations(output))     # W-004
    checks.extend(check_quotes(output, research, gatsby_text))  # W-005, W-006, W-007
    checks.extend(check_theme_evidence(output, research))  # W-009
    
    # LLM checks with fallback
    if use_llm:
        try:
            checks.append(await llm_check_thesis(output))  # W-003
            checks.append(await llm_check_summary(output))  # W-008
        except APIError:
            # Fall back to heuristics
            checks.append(heuristic_check_thesis(output))
            checks.append(heuristic_check_summary(output))
    else:
        checks.append(heuristic_check_thesis(output))
        checks.append(heuristic_check_summary(output))
    
    return EvalResult(checks=checks)
```

---

## 11. Observability

### What Gets Logged to Langfuse

| Event | Data |
|-------|------|
| Eval start | `eval_type`, `agent`, `attempt_number` |
| Each check | `check_id`, `passed`, `reasoning`, `latency_ms` |
| Retry | `attempt`, `feedback_given`, `checks_failed` |
| Feedback loop | `loop_number`, `themes_requested`, `quotes_added` |
| Self-critique | `cycle`, `critical_issues`, `revisions_requested` |
| Error | `error_type`, `message`, `recovery_action` |
| Eval complete | `all_passed`, `critical_passed`, `warnings`, `total_latency` |

### Trace Structure

```
gatsby_analysis (trace)
â”œâ”€â”€ research (span)
â”‚   â”œâ”€â”€ research_agent_call (generation)
â”‚   â””â”€â”€ research_eval (span)
â”‚       â”œâ”€â”€ R-001_check (event)
â”‚       â”œâ”€â”€ R-002_check (event)
â”‚       â””â”€â”€ ...
â”œâ”€â”€ planning (span)
â”‚   â”œâ”€â”€ planner_agent_call (generation)
â”‚   â””â”€â”€ planner_eval (span)
â”œâ”€â”€ writing_sections (span)
â”‚   â”œâ”€â”€ section_1 (span) [parallel]
â”‚   â”œâ”€â”€ section_2 (span) [parallel]
â”‚   â””â”€â”€ ...
â”œâ”€â”€ synthesis (span)
â”‚   â””â”€â”€ synthesizer_agent_call (generation)
â”œâ”€â”€ self_critique (span)
â”‚   â”œâ”€â”€ critique_cycle_1 (span)
â”‚   â””â”€â”€ critique_cycle_2 (span)
â”œâ”€â”€ writing_eval (span)
â”‚   â””â”€â”€ [may trigger feedback_loop]
â”œâ”€â”€ feedback_loop (span) [if triggered]
â”‚   â”œâ”€â”€ targeted_research (span)
â”‚   â””â”€â”€ rewrite (span)
â””â”€â”€ translation (span)
    â”œâ”€â”€ spanish (span) [parallel]
    â”‚   â”œâ”€â”€ translation_agent_call (generation)
    â”‚   â””â”€â”€ translation_eval (span)
    â””â”€â”€ mandarin (span) [parallel]
        â””â”€â”€ ...
```

---

## 12. Success Criteria

### Pipeline Passes When:

| Stage | Criteria |
|-------|----------|
| Research | All critical checks (R-001 through R-005) pass |
| Planner | All critical checks (P-001 through P-006) pass |
| Section Writers | All critical checks (S-001 through S-004) pass for each section |
| Synthesizer + Self-Critique | Self-critique cycle completes |
| Writing | All critical checks (W-001 through W-009) pass |
| Translation (Spanish) | All critical checks (T-001 through T-007) pass |
| Translation (Mandarin) | All critical checks (T-001 through T-007) pass |

### Quality Warnings Surface When:

- Any non-critical check fails
- Max retries hit but critical checks eventually passed
- Heuristic fallback was used instead of LLM-as-judge
- Feedback loop was triggered (even if successful)
- Any error occurred (even if recovered)

---

## Appendix A: Check ID Reference

| ID | Agent | Check | Critical |
|----|-------|-------|----------|
| R-001 | Research | Quotes exist in source | âœ… |
| R-002 | Research | Covers all 7 themes | âœ… |
| R-003 | Research | Min 5 quotes per theme | âœ… |
| R-004 | Research | Min 35 total quotes | âœ… |
| R-005 | Research | Chapter reference exists | âœ… |
| R-101 | Research | Context accurate | âŒ |
| R-102 | Research | Quotes substantive | âŒ |
| P-001 | Planner | Has thesis statement | âœ… |
| P-002 | Planner | Has introduction section | âœ… |
| P-003 | Planner | Has conclusion section | âœ… |
| P-004 | Planner | All themes assigned | âœ… |
| P-005 | Planner | Word targets in range | âœ… |
| P-006 | Planner | Each section has quotes | âœ… |
| P-101 | Planner | Balanced section lengths | âŒ |
| P-102 | Planner | Logical theme grouping | âŒ |
| S-001 | Section Writer | Word count within 20% | âœ… |
| S-002 | Section Writer | Uses assigned quotes | âœ… |
| S-003 | Section Writer | No hallucinated quotes | âœ… |
| S-004 | Section Writer | Has citations | âœ… |
| S-101 | Section Writer | Claim-evidence-analysis | âŒ |
| S-102 | Section Writer | Academic tone | âŒ |
| W-001 | Writing | Essay 2500-3500 words | âœ… |
| W-001b | Writing | Essay 9-11 pages | âœ… |
| W-002 | Writing | Summary 180-220 words | âœ… |
| W-003 | Writing | Has thesis | âœ… |
| W-004 | Writing | 10+ citations | âœ… |
| W-005 | Writing | Quotes verified | âœ… |
| W-006 | Writing | Uses research quotes | âœ… |
| W-007 | Writing | No hallucinated quotes | âœ… |
| W-008 | Writing | Summary captures argument | âœ… |
| W-009 | Writing | Themes have sufficient evidence | âœ… |
| W-101 | Writing | Coherent structure | âŒ |
| W-102 | Writing | Academic tone | âŒ |
| W-103 | Writing | Good transitions | âŒ |
| T-001 | Translation | No untranslated English | âœ… |
| T-002 | Translation | Citations preserved | âœ… |
| T-003 | Translation | Back-translation >0.85 | âœ… |
| T-004 | Translation | LLM confirms meaning | âœ… |
| T-005 | Translation | Names consistent | âœ… |
| T-006 | Translation | Names not semantically translated | âœ… |
| T-007 | Translation | Correct target language | âœ… |
| T-101 | Translation | Word count within 20% | âŒ |
| T-102 | Translation | Literary terms preserved | âŒ |

**Total: 40 checks (30 critical, 10 non-critical)**

---

*This document is the source of truth for evaluation criteria. Edit directly; do not create copies.*

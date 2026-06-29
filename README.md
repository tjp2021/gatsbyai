# GatsbyAI

A multi-agent system that produces a scholarly literary analysis of metaphors in
*The Great Gatsby* — with citations, an executive summary, and Spanish + Mandarin
translations.

> **Context:** My first multi-agent orchestration project — a reference
> implementation exploring eval-driven agent architecture. Originally built as
> supplementary work for a Treasury IT Specialist (AI) application. It's an
> architecture demonstration, not a prompt-engineering exercise.

## Pipeline

    SOURCE TEXT → RESEARCH → PLAN → WRITE → SYNTHESIZE → SELF-CRITIQUE → EVALUATE → TRANSLATE → OUTPUT
                     ▲                                         │
                     └──────────────── needs more quotes ──────┘

Specialized agents (research, planner, section-writer, synthesizer, self-critique,
translator) coordinated by an orchestrator with explicit state and a feedback loop.

## Approach: eval-driven development

Every stage is gated by evals before the pipeline proceeds:

- **Binary checks, not scores** — each eval returns PASS/FAIL with reasoning
- **Critical vs non-critical** — criticals must pass; non-criticals warn
- **Deterministic first** — string/regex/word-count checks before LLM-as-judge
- **Specific failure feedback** — agents are told exactly what to fix
- **Inter-agent feedback** — an eval can send work back to another agent
- **Human-in-the-loop** after max retries — no silent failures

## Stack

Python · Anthropic + OpenAI · Pydantic · Langfuse (tracing) · pytest (unit / integration / e2e)

## Status

Reference implementation / learning project — my first multi-agent build.
See `docs/` for the PRD, structure, and evaluation framework.

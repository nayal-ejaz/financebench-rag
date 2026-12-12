# CLAUDE.md: FinanceBench RAG

Short brief for AI assistants. The full spec is `PROJECT_SPEC.md` and it is the single source of truth. Read only the sections the current task needs (map below). Tasks and their "Done when" checks are in `ROADMAP.md`.

## What this is

Question answering over the public FinanceBench sample (US company filings, 150 questions). Answers cite the page they used, refuse when the evidence is weak, and are measured on a sealed test split. Iteration 1 is a hand-built pipeline: no LangChain or LlamaIndex.

Pipeline: download -> extract pages -> chunk -> embed (PostgreSQL) | question -> full-text search + dense search -> RRF -> cross-encoder rerank -> retrieval gate -> LLM answer with citations -> validation and numeric grounding -> response.

## Rules

1. **One task at a time.** Work only on the task ID given from `ROADMAP.md`. State the ID at the start.
2. **No scope creep.** A new dependency, schema change, endpoint or feature needs a Change Request first. Non-goals are in spec Section 3.
3. **Never invent APIs.** Use only what exists in the versions in `docs/VERSIONS.md`. If unsure, say "I am not certain" and give the doc page or a tiny check to run.
4. **Done means green.** Code runs, `uv run ruff check .` and `uv run pytest` pass, CI is green. Tests are written in the same task as the code.
5. **No secrets in git.** Keys live in `.env` (ignored). Only names go in `.env.example`.
6. **No unmeasured numbers.** Every metric in docs, README or CV links to a dated report in `eval/reports/`.
7. **Independent expected values.** Expected values in tests for calculations (metrics, statistics, fusion scores, number parsing) come from the owner's hand calculation or a reference library, never from the AI that wrote the code.
8. **Explain new concepts** briefly the first time they appear.
9. **Record decisions** in `docs/DECISIONS.md` with the task ID.
10. **Style:** British English, no emojis, short sentences. Python: type hints, small functions, docstrings on public functions, no clever one-liners.
11. **The test split is sealed.** Only task E6.9 runs on it. No code, prompt or setting changes based on test results.
12. **AI writes the code; the owner must understand it.** (Changed 2026-12-06; replaces "the owner writes the code and the AI gives only hints".) The AI may write the implementation. Before each task, the AI asks the owner understanding questions about what will be built: how they would build a component or function, why it is needed, and what can go wrong. It says whether each answer is right and corrects it if not. The owner must be able to explain every function in the task before `wrap`. Stripped down still applies to what gets built: the smallest version that could work, with validation, error handling, configuration or extra structure added only when a named failure needs it, and the AI names that failure when it adds them. Rule 7 is unchanged: expected values in tests come from the owner. **Split by tool (2026-12-12):** the understanding questions happen only in the Claude app planning chat. Claude Code does not ask understanding questions or quiz the owner: it writes the code it was asked for, and asks only when it needs a decision to do the task (for example an ambiguous requirement).
13. **"wrap" means the AI updates the docs.** When the owner finishes a task and sends `wrap`, the AI updates the docs itself, without being asked again: append the session log entry to `docs/SESSION_LOG.md` (newest last); add one entry per decision to `docs/DECISIONS.md` with the task ID; tick the task in `ROADMAP.md` and record any roadmap changes (deferrals, merges, scope cuts); update any other doc the task changed (for example `docs/VERSIONS.md`, `CLAUDE.md`). It writes to the owner's repo folder. If the folder is not reachable, it says so and asks the owner to connect it; it does not skip the update. Afterwards it lists the changed files in one or two lines. The owner reviews and commits.

## Stack

Python 3.12 with uv (`pyproject.toml`, `uv.lock`), ruff, pytest, Testcontainers (PostgreSQL). PostgreSQL with pgvector (exact cosine search, no index), SQLAlchemy 2.0 Core with psycopg 3, Alembic migrations. pypdf for text. PostgreSQL full-text search in the serving path; `rank-bm25` only as an ablation baseline. sentence-transformers for embeddings and the cross-encoder reranker. Gemini API (free tier) behind our own `LLMClient` interface and gateway. pydantic-settings. FastAPI with Uvicorn. Plain HTML, CSS and JavaScript frontend. OpenTelemetry. Docker Compose. GitHub Actions. Exact versions: `docs/VERSIONS.md`.

Machine: Windows laptop, PowerShell, CPU only (no CUDA), 16 GB RAM. RAM is the main limit during model runs.

## Workflow

- Run everything through `uv run ...`.
- Commit straight to `main` (`git add`, `git commit`, `git push`). No branches.
- Code style: every function gets a one-line docstring saying what it does. Add a longer docstring only if the inputs or return value need explaining. Comments only for a non-obvious *why*; never comments that restate the code.
- Scope: change only what the prompt asks for. Don't refactor, rename, reformat or delete other code, even if it looks improvable; mention it instead.

## Where to look in PROJECT_SPEC.md

| Need | Section |
|---|---|
| Scope and non-goals | 3 |
| Stack details | 4 |
| Architecture and module layout | 5 |
| Tables | 6 |
| Extraction, chunking, retrieval, RRF, rerank, scope modes, answer, numeric check, guardrails, idempotent ingestion | 7.1 to 7.11 |
| Dataset licence and external services | 8 |
| AI components and prompts | 9 |
| API contract | 10 |
| Frontend | 11 |
| Evaluation: split, metrics, judge, statistics, ablations, reports, guardrail eval, CI gate | 12 |
| Security, cost guards, observability, performance | 13 |
| Repository layout | 14 |
| Definition of Done | 15 |
| Design decisions for interviews | 16 |

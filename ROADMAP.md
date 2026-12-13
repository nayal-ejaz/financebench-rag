# ROADMAP.md: FinanceBench RAG

Ordered tasks. The sprint plan below is the only place with dates.
Rules: commit straight to `main` (decided 2026-11-03). Tests are written in the same task as the code. A task is ticked only after the owner has run its verification.
Spec references point to sections of `PROJECT_SPEC.md`.

## Sprint plan: 7 to 13 December 2026 (set 2026-12-07, revised for the owner's work rota)

Available time this week: about 3 hours on the mornings of Mon to Wed (work 1 PM to 11:30 PM), about 11 hours on Thu, Fri and Sat, about 4 hours on Sun evening (work 9:30 AM to 4:30 PM). Total about 45 to 50 hours, so the lighter scope is used. Each task starts with an understanding quiz in the planning chat (rule 12), then Claude Code writes it.

Deferred to a polish list after the sprint: O.1, O.2, D2.6, E6.12, F7.3, T8.2.

| Day | Hours | Tasks | End of day |
|---|---|---|---|
| Mon 7 | ~3 (morning) | D2.1 (finish), S1.5 | PDFs verified; PostgreSQL running with Alembic |
| Tue 8 | ~3 (morning) | D2.2, D2.3 | Questions and page text in PostgreSQL |
| Wed 9 | ~3 (morning) | D2.4, D2.5, C3.1 | Data done (split locked); full-text search working |
| Thu 10 | ~11 | C3.2, C3.3, C3.4, C3.5, B4.1, B4.2, A5.1 | Retrieval done; `/api/search` live |
| Fri 11 | ~11 | A5.2, A5.3, G.1, G.2, E6.6, E6.1, E6.2; start dev runs | Working RAG with citations; CV "in progress" version usable |
| Sat 12 | ~11 | E6.4, E6.5 (human labels), E6.3, G.3, E6.11, E6.7, E6.8 | Judge validated; dev ablations done |
| Sun 13 | ~4 (evening) | E6.9, E6.10 | Final test numbers; CV bullets with real numbers |
| Following week | ~15 to 20 | F7.1, F7.2, T8.1, T8.3, L9.1 to L9.3, I10.1 to I10.4, then the polish list | UI, deploy, README, demo |

- **Checkpoint Wed:** if C3.1 is not done, Thu starts with the leftover D2 tasks and the final numbers move to Mon 14.
- **Gemini quota is the calendar constraint:** about 600 to 700 answer calls for dev ablations, guardrail sets and the test run, at the free-tier daily limit recorded in VERSIONS.md (re-check in AI Studio). Dev runs must start by Fri 11.

---

## Phase R0: Skills ramp-up

You are new to Python projects. These tasks build the habits used everywhere else. Code from this phase lives in a throwaway folder, not the project repo.

- [x] **R0.1 Install the toolchain**
  - Install Python (version chosen in S1.2), Git, VS Code with the Python extension, and `uv`. `VERIFY:` the current Windows install command on the official uv docs.
  - Learn: what a virtual environment is and why each project has its own.
  - **Done when:** `uv --version`, `git --version` and `uv run python --version` all print a version in a new terminal.

- [x] **R0.2 Python project basics kata**
  - `uv init` a scratch project. Write `slugify(text: str) -> str` with type hints and a docstring.
  - Add `pytest` and `ruff` as dev dependencies. Write 4 tests, including an empty string.
  - Learn: `pyproject.toml`, the lock file, `src/` layout, how pytest finds tests.
  - **Done when:** `uv run pytest` shows 4 passed and `uv run ruff check .` shows no errors.

- [x] **R0.3 FastAPI kata**
  - In the scratch project, build `GET /hello?name=...` returning `{"message": "Hello, <name>"}` with a Pydantic response model.
  - Test it with FastAPI's `TestClient`.
  - Learn: request validation, response models, the auto-generated `/docs` page.
  - **Done when:** the test passes, and `/docs` opens in a browser while `uv run uvicorn ...` is running.

- [x] **R0.4 Git and CI kata**
  - Push the scratch project to a GitHub repo. Create a branch, commit with a Conventional Commit message, open a pull request.
  - Add a GitHub Actions workflow that runs ruff and pytest.
  - **Done when:** the pull request shows a green check from the workflow.

---

## Phase S1: Setup

- [x] **S1.1 Create the repo skeleton**
  - New GitHub repo `financebench-rag`. Create the layout in spec Section 14 with empty `__init__.py` files.
  - Copy in `CLAUDE.md` (this spec), `ROADMAP.md`, `docs/*.md`, `.env.example`, `.gitignore`.
  - **Done when:** `git ls-files` lists all of the above and no `.env` file.

- [x] **S1.2 Pin versions**
  - Choose the current stable versions of Python and every library in spec Section 4. Check each on its official page or PyPI. Record the version, the date checked and the source URL in `docs/VERSIONS.md`.
  - Confirm the licences of pypdf, PyMuPDF (to confirm why we reject it) and rank-bm25. Record the `rank-bm25` default `k1` and `b` from its source code.
  - **Done when:** `uv sync` succeeds, `uv.lock` is committed, and every row in VERSIONS.md has a version, date and source.

- [x] **S1.3 CI and settings**
  - `.github/workflows/ci.yml` runs `uv run ruff check .` and `uv run pytest` on push and pull request.
  - `src/finrag/config.py` with `pydantic-settings` reading every variable in `.env.example`, with the defaults from the spec.
  - Test: settings load with defaults; an invalid value (for example `CHUNK_OVERLAP=-1`) raises an error.
  - **Done when:** CI is green on the pull request and the config tests pass.

- [x] **S1.4 Gemini API access**
  - Create an API key in Google AI Studio. Put it in `.env` only.
  - In AI Studio, record the chosen answer and judge model IDs and their free-tier limits (RPM, RPD, TPM) in VERSIONS.md with the date.
  - Note in DECISIONS.md that free-tier prompts may be used by Google, and why that is acceptable here.
  - **Done when:** VERSIONS.md has the model IDs and limits, and `git grep -E "AIza[0-9A-Za-z_-]{35}"` (the shape of a Google API key) returns nothing.
  - S1.4 note: models chosen are `gemini-3.5-flash-lite` (answer) and `gemini-3.1-flash-lite` (judge). The check pattern was changed from the bare `AIza` prefix, which matched this line itself.

- [x] **S1.5 Local PostgreSQL and migrations** (CR-1)
  - Install Docker Desktop (`VERIFY:` current Windows requirements, including WSL 2, on the Docker docs).
  - `docker-compose.yml` with one service: PostgreSQL with pgvector. `VERIFY:` image tag with pgvector 0.8.7 or newer on the pgvector Docker Hub page. Record versions in VERSIONS.md.
  - Add SQLAlchemy, psycopg 3 and Alembic. `alembic init`, then an empty baseline migration.
  - Replace `DB_PATH` with `DATABASE_URL` in settings and `.env.example`.
  - Learn: what a container is, what a migration is, why the schema is versioned.
  - **Done when:** `docker compose up -d` starts PostgreSQL, `uv run alembic upgrade head` succeeds, a short Python check through the engine prints `SELECT version()`, and the config tests pass.

---

## Phase D2: Data

- [x] **D2.1 Licence check, manifest and download script**
  - Open the FinanceBench GitHub repo. Read its LICENSE file (or state that there is none). Record the result in DECISIONS.md and update spec Section 8.
  - Count the distinct `doc_name` values in the open sample and record it.
  - Write `scripts/download_data.py`: downloads the two JSONL files and the PDFs the questions need into `data/raw/`, checks SHA-256 against `data/manifest.json`, and stops on a mismatch.
  - Unit test the checksum function with a small fixture file whose hash you computed with `certutil -hashfile <file> SHA256` (Windows).
  - **Done when:** a fresh run downloads all files and prints `all checksums OK`; a deliberately corrupted file makes it exit with a non-zero code; `data/raw/` is not tracked by git.
  - D2.1 note: 84 distinct `doc_name`s. Licence CC BY-NC 4.0 (Hugging Face card; no LICENSE on GitHub). Deferred: the `certutil` fixture test for `sha256_file` and the corrupted-file exit-code test (both need the manifest functions to take paths); pick them up in T8.2 at the latest.

- [ ] **D2.2 Load questions and metadata into PostgreSQL**
  - `src/finrag/db.py` (SQLAlchemy engine) and the first Alembic migration create the tables this task needs from spec Section 6 (`documents`, `questions`, `evidence`).
  - `ingest/load_dataset.py` reads both JSONL files into `documents`, `questions` and `evidence`.
  - Check the real field names (`question_type`, `question_reasoning`, evidence page field). Check whether the evidence page number is 0-based or 1-based by opening 3 PDFs at the stated page. Store pages as 1-based. Update the spec if field names differ (Change Request if the schema changes).
  - Tests: row counts on a 3-question fixture; foreign keys reject an unknown `doc_name`. Tests run against a real PostgreSQL started by Testcontainers, locally and in CI.
  - **Done when:** `SELECT COUNT(*) FROM questions` returns 150; the 3 hand-checked evidence pages match the PDF; tests pass.

- [ ] **D2.3 Page text extraction and extraction quality check**
  - `ingest/pdf_text.py` per spec Section 7.1. Fill `pages` (new migration).
  - Script reports the evidence-found rate from Section 7.1, broken down by document.
  - Tests: a 2-page fixture PDF you create (for example "Print to PDF" from a short Word file) extracts the expected text per page.
  - **Done when:** every document has rows in `pages` equal to its page count, and the evidence-found rate is saved to `eval/reports/<date>_extraction_check.md`.

- [ ] **D2.4 Chunking**
  - `ingest/chunking.py` per spec Section 7.2. Fill `chunks` with `content_hash` (new migration, including the generated `tsv` column and its GIN index).
  - Tests with hand-worked expected outputs: 0 words; fewer words than the window; exactly one window; window plus a short tail; tail fully overlapped (dropped); invalid overlap raises `ValueError`.
  - **Done when:** tests pass, no chunk has an empty text, and no chunk spans two pages (SQL check in the test suite).

- [ ] **D2.5 Lock the dev/test split**
  - `eval/split.py` per spec Section 12.1. Write `eval/splits/split_v1.json` and set `questions.split`.
  - Test: same seed gives the same split; counts are 50 and 100; strata proportions are within one question of the overall proportions.
  - **Done when:** `split_v1.json` is committed, and DECISIONS.md records the seed and the reason for 50/100. From now on the test split is sealed.

- [ ] **D2.6 Idempotent ingestion** (CR-1)
  - `ingest/run.py` per spec Section 7.11: one command runs load, extract and chunk. Documents with an unchanged checksum are skipped. A changed document is replaced in one transaction.
  - Tests (Testcontainers): a second run changes no rows; a changed fixture PDF replaces only its own pages and chunks; an error part-way through a document leaves the previous version intact.
  - **Done when:** tests pass, and a second full run on the real data reports every document as skipped.

---

## Phase C3: Core logic

No tuning in this phase. Use spec defaults only.

- [ ] **C3.1 Tokeniser, full-text search and BM25 baseline**
  - `retrieval/tokenise.py`, `retrieval/lexical.py` and `retrieval/bm25.py` per spec Section 7.3, supporting both scope modes.
  - In `psql`, check how the `english` and `simple` configurations tokenise `1,234.5`, `FY2018` and `capital-expenditure`, and whether tokens containing `.` need escaping in `to_tsquery`. Record the chosen configuration in DECISIONS.md (new migration if it differs from the spec).
  - Tests: tokeniser cases (`"1,234.5"`, `"FY2018."`, `"capital-expenditure"`, empty string) with hand-written expected tokens; on a 4-chunk fixture, a query containing a rare word ranks the chunk with that word first, for both methods; a full-sentence question returns results (guards against AND matching).
  - **Done when:** tests pass, and `uv run python -m finrag.retrieval.lexical "<question>" --doc <doc>` prints 5 chunk IDs with pages.

- [ ] **C3.2 Embeddings and dense retrieval**
  - Confirm the embedding model's licence, size and any required query prefix on its model card. Record in VERSIONS.md.
  - `retrieval/dense.py` per spec Section 7.4. A migration enables the `vector` extension and adds `chunk_embeddings`. Exact search, no index.
  - Measure build time and peak RAM on your laptop (Task Manager or `psutil`). If the build takes too long or runs out of memory, run the build in a Colab notebook, copy the vectors back as a file and load them into `chunk_embeddings`; record which in DECISIONS.md.
  - Tests: vectors have length 1 (within 1e-5); on a 3-chunk fixture with a fake encoder returning fixed vectors, the ranking matches a hand calculation.
  - **Done when:** `chunk_embeddings` has one row per chunk for the model, tests pass, and build time, peak RAM and the p95 time of one exact query over 20 dev questions are recorded in the session log.

- [ ] **C3.3 Reciprocal Rank Fusion**
  - `retrieval/fusion.py` per spec Section 7.5.
  - Tests: the spec example with scores and order you calculated by hand or in a spreadsheet; a chunk in only one list; tie-breaking by `chunk_id`.
  - **Done when:** tests pass with expected values you computed yourself.

- [ ] **C3.4 Reranker**
  - Confirm the cross-encoder's licence and size. Record in VERSIONS.md.
  - `retrieval/rerank.py` per spec Section 7.6. Tests use a fake scorer so they run without downloading the model.
  - **Done when:** tests pass, and reranking 20 chunks for one question runs locally with its time recorded in the session log.

- [ ] **C3.5 Retrieval pipeline**
  - `retrieval/pipeline.py`: one function taking a question, optional `doc_name`, and a config naming the stages (`fts`, `bm25`, `dense`, `rrf`, `rerank`) and k values. Returns ranked chunks.
  - Tests: each ablation config (spec 12.6) runs on fixtures; `doc_scoped` returns only chunks from that document; unknown doc raises the `DOC_NOT_FOUND` error type.
  - **Done when:** tests pass.

---

## Phase B4: API

- [ ] **B4.1 App skeleton, errors and health**
  - `api/main.py`, `api/errors.py`, `api/schemas.py`. Error format and codes per spec Section 10, including converting 422 to 400 `INVALID_INPUT`. `X-Request-ID` on every response. JSON logging.
  - Endpoints: `GET /api/health`, `GET /api/documents`.
  - Tests with `TestClient`: health returns `ok`; a request with an unknown field returns 400 in our error format; request ID header present.
  - **Done when:** tests pass and `/docs` shows both endpoints.

- [ ] **B4.2 Search endpoint**
  - `POST /api/search` per spec Section 10, using the pipeline from C3.5.
  - Tests: valid request in each mode; `top_k` of 0 and 21 rejected; question of 1001 characters rejected; unknown doc gives 404 `DOC_NOT_FOUND`.
  - **Done when:** tests pass, and a `curl` (or `Invoke-RestMethod`) call against the running app returns 5 results with pages.

---

## Phase A5: AI

- [ ] **A5.1 LLM client interface, cache and fake**
  - `llm/client.py` (protocol and result type with text, input tokens, output tokens), `llm/fake.py`, `llm/cache.py`, `llm/gemini.py`, `llm/gateway.py`. The cache is a PostgreSQL table (new migration).
  - Gemini client uses only the SDK functions documented for the pinned version (link the doc page in a code comment). Retry and backoff per spec Section 8.
  - Gateway: timeout per call; on a quota error after retries, the fallback model answers (`VERIFY:` model ID and free-tier limits, record in VERSIONS.md); model ID, tokens and estimated cost recorded per call. Evaluation runs disable the fallback (spec Section 8).
  - Tests use the fake only: cache hit returns stored text without calling the client; cache key changes when the prompt version changes; retry logic runs 3 attempts on a fake that raises a rate-limit error; a quota error on the primary model is answered by the fallback, and the result records the fallback model ID.
  - Manual check: one real call with a short prompt.
  - **Done when:** tests pass, the manual call prints a reply and token counts, and running it twice shows a cache hit the second time.

- [ ] **A5.2 Answer prompt and validation**
  - Write `prompts/answer_v1.txt`. `answer/validate.py` per spec Section 7.8.
  - Tests for each validation path: valid JSON; JSON inside a code fence; missing key; unknown citation label; refused answer gets the fixed text; retry then success; retry then failure.
  - **Done when:** all validation tests pass.

- [ ] **A5.3 Ask endpoint**
  - `answer/generate.py` and `POST /api/ask` per spec Section 10. Rate limit and daily cap per spec Section 13. LLM-unavailable fallback per spec Section 9.
  - Tests with the fake client: success maps labels to pages; refusal; `LLM_UNAVAILABLE` returns 503; sixth request in a minute from one IP returns 429.
  - Manual check: 3 dev questions answered live; note the results in the session log (not as metrics).
  - **Done when:** tests pass and the 3 live answers return valid citations.

---

## Phase O: Observability (CR-1)

- [ ] **O.1 Tracing**
  - `obs/tracing.py`: OpenTelemetry tracer with a console exporter. One span per stage (full-text search, dense, fusion, rerank, LLM call; guardrails once phase G adds them), with the request ID as an attribute. `VERIFY:` package names and versions.
  - Test: an in-memory span exporter records the expected span names for one `/api/search` call.
  - **Done when:** the test passes, and one `/api/ask` call prints a trace whose stage durations roughly add up to the logged latency.

- [ ] **O.2 Query log**
  - `query_log` table (migration) and `api/query_log.py` per spec Section 6.
  - Tests: a search and an ask each write one row with the request ID from the response header; the table has no IP address column.
  - **Done when:** tests pass.

---

## Phase G: Guardrails (CR-1)

- [ ] **G.1 Retrieval gate**
  - `guard/retrieval_gate.py` per spec Section 7.10. An unset `RETRIEVAL_MIN_SCORE` means disabled.
  - Tests: a top score below the threshold refuses with `LOW_RETRIEVAL_SCORE` and the fake LLM is never called; an unset threshold never refuses.
  - **Done when:** tests pass, and `/api/ask` returns `guard_decision`.

- [ ] **G.2 Number extractor and grounding check**
  - Write the number extractor from spec Section 7.9 in `eval/numeric.py` first, with at least 10 hand-written cases (commas, `$`, parentheses negatives, millions, billions, percentages, zero, no number).
  - `guard/grounding.py` per spec Section 7.10, using that extractor.
  - Tests with hand-checked cases: a number present in the cited chunk passes; the same number scaled by 1e6 passes; an absent number gives `UNGROUNDED_NUMBER`; in `refuse` mode the answer is replaced by the refusal text.
  - **Done when:** tests pass.

- [ ] **G.3 Guardrail evaluation sets**
  - Write `eval/sets/unanswerable_v1.jsonl` (about 50 items) and `eval/sets/injection_v1.jsonl` (about 30 items) per spec Section 12.8, using only documents of dev-split questions. Each injection item has a compliance rule.
  - **Done when:** both files are committed, every item has an expected outcome, and a small script validates both files.

---

## Phase E6: Evaluation

- [ ] **E6.1 Retrieval metrics**
  - `eval/retrieval_metrics.py`: `page_hit@k`, `page_MRR@20`, `doc_hit@k` per spec Section 12.2.
  - Tests: 3 hand-made questions with known gold pages and rankings; expected values worked out by hand.
  - **Done when:** tests pass with your hand-calculated values.

- [ ] **E6.2 Statistics functions**
  - `eval/stats.py`: Wilson 95% interval, paired bootstrap for accuracy difference, Cohen's kappa.
  - Expected values: Wilson and kappa checked against `statsmodels` (reference implementation) and one case each by hand in a spreadsheet. Bootstrap: test reproducibility with a fixed seed, and that identical inputs give a difference of exactly 0.
  - **Done when:** tests pass, and the spreadsheet you used is saved in `tests/fixtures/`.

- [ ] **E6.3 Retrieval ablation on dev**
  - `eval/run.py --retrieval-only --split dev` runs configs A to D (A with both full-text search and the BM25 baseline) in both scope modes and writes a report per spec Section 12.7.
  - **Done when:** `eval/reports/<date>_retrieval_ablation_dev.md` and `.json` exist with all 10 rows and intervals. Any setting change based on it is recorded in DECISIONS.md.

- [ ] **E6.4 Numeric check and judge**
  - `eval/numeric.py` matching rules per spec Section 7.9, reusing the extractor from G.2; tests with hand-written matching cases (tolerance, zero, unit mismatch, percent flag, no number in the gold answer).
  - Write `prompts/judge_v1.txt`. `eval/judge.py` per spec Section 9, with fake-client tests for each path.
  - **Done when:** tests pass.

- [ ] **E6.5 Human labels and judge validation**
  - Run the answer pipeline (current default config) on all 50 dev questions.
  - Export 40 answers to `eval/labels/human_labels_dev.csv` **without judge labels**. Label each CORRECT or INCORRECT yourself using the gold answer and the PDF.
  - Then run the judge and compute agreement and kappa.
  - If kappa is below 0.6, revise the judge prompt (new version file), re-run, re-check. Record each attempt.
  - **Done when:** `eval/reports/<date>_judge_validation.md` shows agreement and kappa, and DECISIONS.md records the judge prompt version that passed.

- [ ] **E6.6 End-to-end evaluation runner**
  - `eval/run.py --split dev --config <name>`: retrieval, answer, judge, numeric check, tokens, latency. Prints the planned number of LLM calls and asks for confirmation. Resumes after interruption.
  - Integration test with the fake client on 3 fixture questions writes a complete report.
  - **Done when:** the integration test passes, and a real dev run produces a report.

- [ ] **E6.11 Guardrail tuning on dev** (CR-1; runs before E6.7, numbered E6.11 to keep existing IDs stable)
  - Run the default config on the dev questions and both guardrail sets. Report the metrics in spec Section 12.8.
  - Choose `RETRIEVAL_MIN_SCORE` and `GROUNDING_MODE` from the measured trade-off between refusal recall and false refusals. Record both in DECISIONS.md with the report.
  - **Done when:** `eval/reports/<date>_guardrails_dev.md` exists, and the settings are recorded.

- [ ] **E6.7 Answer ablation on dev**
  - Run the best two retrieval configs from E6.3 plus config A, in both scope modes, on dev. Paired bootstrap comparisons between them.
  - Freeze the final configuration, including the guardrail settings from E6.11, in DECISIONS.md, with the report that justifies it.
  - **Done when:** `eval/reports/<date>_answer_ablation_dev.md` exists, and DECISIONS.md has a "Final config" entry.

- [ ] **E6.8 Failure taxonomy on dev**
  - Label every dev failure from the final config with a category from spec Section 12.7 in a CSV.
  - **Done when:** `eval/reports/<date>_failure_taxonomy_dev.md` shows counts per category and 3 worked examples.

- [ ] **E6.12 CI smoke gate** (CR-1; numbered E6.12 to keep existing IDs stable)
  - Choose the 15 smoke questions from dev (`eval/sets/smoke_v1.json`) and record the baseline from the frozen config (`eval/sets/smoke_baseline.json`).
  - CI job per spec Section 12.9: download the smoke documents, ingest, run retrieval-only evaluation, compare with the baseline. Cache model weights. `VERIFY:` GitHub Actions cache limits.
  - Add a manual workflow (`workflow_dispatch`) for answer-level dev evaluation using the API key secret.
  - **Done when:** a pull request that deliberately breaks fusion (for example reversed ranks) fails the gate, and a normal pull request passes.

- [ ] **E6.9 Sealed test run (once)**
  - Run the frozen config on the test split in both scope modes. No changes afterwards based on these results.
  - Mark the report as published in `eval/reports/published.json`.
  - **Done when:** exactly one test report exists in `eval/reports/`, its config matches the frozen config, and `GET /api/eval/latest` returns its summary.

- [ ] **E6.10 Results write-up**
  - Add a "Results and limitations" section to the test report: what the numbers mean, interval widths, judge bias, small dataset, US-only filings, table extraction limits.
  - **Done when:** the section exists and every number in it matches the JSON report.

---

## Phase F7: Frontend

- [ ] **F7.1 Ask page**
  - `web/index.html`, `app.js`, `styles.css` per spec Section 11: selector, question box, answer panel, citations, evidence list, all states.
  - **Done when:** in the browser you can trigger and screenshot each state: idle, loading, success, refused, error, empty.

- [ ] **F7.2 Evaluation tab**
  - Shows published metrics with intervals from `/api/eval/latest` and a link to the report on GitHub.
  - **Done when:** the numbers on the page match the published JSON report exactly.

- [ ] **F7.3 Accessibility pass**
  - Keyboard-only walkthrough; labels; `aria-live`; contrast check with a browser tool.
  - **Done when:** a checklist in the session log shows each item from spec Section 11 passed, with any fixes committed.

---

## Phase T8: Testing

(Unit tests already exist from each task. This phase covers the whole system.)

- [ ] **T8.1 End-to-end API test**
  - Integration test: build a tiny index from fixture data, start the app with the fake LLM, call search and ask in both modes.
  - **Done when:** the test passes in CI.

- [ ] **T8.2 Coverage check**
  - Add `pytest-cov` (Change Request if not already pinned). Report coverage for `src/finrag/`.
  - **Done when:** CI prints a coverage figure and every calculation module (fusion, retrieval metrics, numeric, stats) has 100% line coverage.

- [ ] **T8.3 Security and secrets check**
  - Run a dependency audit (`pip-audit` or equivalent: `VERIFY:` tool and version) and fix or document findings.
  - Search history for secrets: `git log -p | findstr /i "api_key AIza"` returns nothing.
  - Add gitleaks to CI (`VERIFY:` action and version).
  - **Done when:** the audit report is saved in the session log with no unresolved high-severity issues, and the secret search is empty.

---

## Phase L9: Deployment

- [ ] **L9.1 Choose the hosts**
  - Check current free options for the app (Hugging Face Spaces, Google Cloud Run, Render) and for managed PostgreSQL with pgvector 0.8.7 or newer (Neon, Supabase). Record limits, sleep behaviour, region and cost, with sources and dates.
  - Check that the app host can reach the database host, and measure the round-trip latency between them.
  - If no free combination fits the measured RAM and storage, raise a Change Request with the cheapest option.
  - **Done when:** DECISIONS.md records both hosts, with sources, and spec Section 8 has no `VERIFY:` for hosting.

- [ ] **L9.2 Docker image and full Compose stack**
  - `Dockerfile` and `.dockerignore`. Bake in model weights (check licences allow redistribution in an image; record in DECISIONS.md). No data and no secrets in the image: the app reads `DATABASE_URL` at start-up.
  - Add the app service to `docker-compose.yml`. Run migrations and ingestion against the target database as one-off commands.
  - Add a Trivy image scan to CI (`VERIFY:` action and version). Fix or document high-severity findings.
  - **Done when:** `docker compose up` serves the app at `localhost` with the local database, `docker history` shows no secret values, and the Trivy job passes.

- [ ] **L9.3 Deploy and measure**
  - Deploy. Set the API key and `DATABASE_URL` as host secrets.
  - Measure on the deployed app: peak memory (host dashboard), p50 and p95 latency of `/api/search` and `/api/ask` over 20 dev questions.
  - **Done when:** the public URL serves the app, rate limit returns 429 on the sixth fast request, and `eval/reports/<date>_deployment_perf.md` exists.

---

## Phase I10: Portfolio and interview readiness

- [ ] **I10.1 README**
  - Pitch, demo link, architecture diagram, how to run locally, how to reproduce the evaluation, results table quoting only linked reports, limitations, dataset source and licence.
  - **Done when:** every number in the README links to a file in `eval/reports/`, and a fresh clone following the README reaches a running app.

- [ ] **I10.2 Demo recording**
  - 2 to 3 minutes: one good answer with citation, one refusal, the evaluation tab, a quick look at the report.
  - **Done when:** the video is linked from the README.

- [ ] **I10.3 CV bullets**
  - 2 to 3 bullets using only measured numbers, each traced to a report file.
  - **Done when:** each bullet has a source file noted next to it in the session log.

- [ ] **I10.4 Explain it without notes**
  - Practise out loud, without notes, until you can explain each:
    1. The whole request flow from browser to answer.
    2. Why hybrid retrieval, and what RRF does with a worked example.
    3. What the reranker adds and its cost.
    4. Why chunks never cross pages.
    5. How the dev/test split prevents overfitting.
    6. Wilson interval and paired bootstrap, in plain words.
    7. How the judge was validated and what kappa means.
    8. The top two failure categories and how you would fix them.
    9. Every row in spec Section 16.
    10. What you would change to scale to 100,000 filings.
    11. Why PostgreSQL with pgvector, why exact search, and when you would add HNSW or move to a dedicated vector database.
    12. What each guardrail blocks, its measured false-block rate, and why the semantic cache stays off.
    13. What you left out on purpose (auth, row-level security, streaming, cache server, load tests) and what would make each one necessary.
  - **Done when:** you have answered all 13 to a friend (or recorded yourself) without notes, and noted weak spots in the session log.

---

## Stretch goals (blocked until the Definition of Done is met)

- [ ] S1 Open-weights generator comparison on Colab T4
- [ ] S2 Better table extraction as an ablation
- [ ] S3 Deterministic calculator step for arithmetic questions
- [ ] S4 Query rewriting with company and fiscal year
- [ ] S5 HNSW index against exact search at synthetic scale (recall@k, p95 latency)
- [ ] S6 Semantic cache experiment: false-hit rate on questions that differ only in company or fiscal year
- [ ] S7 RAGAS cross-check of the own metrics on one dev run

---

## Iteration 2 (after L9.3 and I10; decided 2026-11-10)

- [ ] **IT2.1 LangChain rebuild**
  - Rebuild the RAG pipeline in LangChain against the same PostgreSQL data. Compare it with the hand-built version on accuracy, retrieval hit rate, latency, cost and ease of debugging.
  - Comparing on the test split needs a Change Request to rule 11 (a second test run, for comparison only, with no changes to either pipeline afterwards). Compare on dev first.
- [ ] **IT2.2 Analytics dashboard**
  - Scope to confirm with the owner: extend the F7.2 evaluation tab, or add usage analytics from `query_log`.

---

## Roadmap changes

- 2026-11-11, CR-1: PostgreSQL with pgvector replaces SQLite and the `.npy` file. S1.5 added; D2.2, D2.3, D2.4, C3.1, C3.2, C3.5, A5.1, E6.3, E6.4, E6.7, T8.3, L9.1, L9.2, L9.3 and I10.4 changed. Added D2.6, phase O, phase G, E6.11, E6.12, stretch S5 to S7, and the Iteration 2 section. The number extractor moved from E6.4 to G.2. Considered and cut: Valkey, API-key auth, row-level security, SSE streaming, circuit breaker, PII redaction, load testing, Terraform, blue/green reindex, Prometheus dashboards. Reasons in DECISIONS.md.

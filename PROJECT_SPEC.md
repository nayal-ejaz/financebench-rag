# PROJECT_SPEC.md: FinanceBench RAG

> `CLAUDE.md` in the repo root is a short brief for AI assistants that points to the sections of this file (slimmed 2026-12-06).
> It is the single source of truth. Changes go through a Change Request, then this file is updated before any code changes.
> Spec version: 1.1 (2026-11-11). CR-1: PostgreSQL with pgvector replaces SQLite and the `.npy` file; guardrails, guardrail evaluation, CI evaluation gate, tracing and idempotent ingestion added. Version 1.0: 2026-11-01.

---

## 0. Rules for any AI assistant in this repo

1. **One task at a time.** Work only on the task ID you were given from `ROADMAP.md`. State the ID at the start.
2. **No scope creep.** Anything not in this spec (new dependency, schema change, new endpoint, new feature) needs a Change Request first. Section 3 lists the non-goals. Do not build them.
3. **Never invent APIs.** Library versions are pinned in `docs/VERSIONS.md`. Use only functions, classes, flags and config keys that exist in those versions. If unsure, say "I am not certain" and give the doc page or a tiny check to run.
4. **Done means green.** Code runs, `ruff check` passes, `pytest` passes, CI is green. Tests are written in the same task as the code.
5. **No secrets in git.** Keys live in `.env` (ignored). Only `.env.example` with names is committed.
6. **No unmeasured numbers.** Any metric in docs, README or CV must link to a dated report in `eval/reports/`. Use `<measured in task X>` until then.
7. **Independent expected values.** Expected values in tests for calculations (metrics, statistics, fusion scores, number parsing) come from a hand calculation, a spreadsheet or a reference library that the owner checks. Never from the AI that wrote the code.
8. **Explain new concepts.** The owner is new to Python projects. Give a short explanation the first time a concept appears.
9. **Record decisions** in `docs/DECISIONS.md` with a link to the task.
10. **Style:** British English, no emojis, short sentences. Python: type hints, small functions, docstrings on public functions, no clever one-liners.
11. **The test split is sealed.** No code, prompt or setting may be changed based on test-split results. Only task E6.9 runs on the test split.
12. **AI writes the code; the owner must understand it.** (Changed 2026-12-06; replaces "the owner writes the code and the AI gives only hints".) The AI may write the implementation. Before each task, the AI asks the owner understanding questions about what will be built: how they would build a component or function, why it is needed, and what can go wrong. It says whether each answer is right and corrects it if not. The owner must be able to explain every function in the task before `wrap`. Stripped down still applies to what gets built: the smallest version that could work, with validation, error handling, configuration or extra structure added only when a named failure needs it, and the AI names that failure when it adds them. Rule 7 is unchanged: expected values in tests come from the owner. **Split by tool (2026-12-12):** the understanding questions happen only in the Claude app planning chat. Claude Code does not ask understanding questions or quiz the owner: it writes the code it was asked for, and asks only when it needs a decision to do the task (for example an ambiguous requirement).
13. **"wrap" means the AI updates the docs.** When the owner finishes a task and sends `wrap`, the AI updates the docs itself, without being asked again: append the session log entry to `docs/SESSION_LOG.md` (newest last); add one entry per decision to `docs/DECISIONS.md` with the task ID; tick the task in `ROADMAP.md` and record any roadmap changes (deferrals, merges, scope cuts); update any other doc the task changed (for example `docs/VERSIONS.md`, `CLAUDE.md`). It writes to the owner's repo folder. If the folder is not reachable, it says so and asks the owner to connect it; it does not skip the update. Afterwards it lists the changed files in one or two lines. The owner reviews and commits.

---

## 1. Pitch

A question-answering system over real US company filings (10-K, 10-Q and similar) from the public FinanceBench sample. It answers with the page it used, shows the evidence, and refuses when the evidence is not there. Its quality is measured on FinanceBench with a sealed test split, confidence intervals and a validated scorer. Every number it claims links to a dated report.

**Example usage**

```
POST /api/ask
{"question": "What is the FY2018 capital expenditure amount (in USD millions) for 3M?",
 "doc_name": "3M_2018_10K"}

-> {"answer": "<model answer>",
    "citations": [{"doc_name": "3M_2018_10K", "page": <page>}],
    "refused": false, ...}
```

(The example question style follows the dataset. Real answers appear only after task A5.3.)

---

## 2. Problem and users

**Problem.** Filings are long (often over 100 pages) and full of tables. Analysts need exact figures with a traceable source. General chatbots answer confidently and often wrongly. The FinanceBench authors reported that GPT-4-Turbo with a retrieval system got 81% of the sample questions wrong or refused them (arXiv 2311.11944, 2023). The lesson: a finance QA system is only useful if its accuracy is measured honestly and every answer can be checked against its source.

**Users**
- Primary (real audience): hiring managers and engineers reviewing an AI engineering portfolio. They read the README, the evaluation report and the code, and try the demo.
- Nominal (in-product): someone asking factual questions about a specific company filing.

---

## 3. Scope

### In scope (MVP)

| ID | Feature | Notes |
|---|---|---|
| F1 | Download and ingest the FinanceBench open-source sample (questions, document metadata, PDFs) | Download script plus manifest with checksums |
| F2 | Page-level text extraction and chunking | Chunks never cross page boundaries |
| F3 | Keyword retrieval: PostgreSQL full-text search, with BM25 as an ablation baseline | Section 7.3 |
| F4 | Dense retrieval (embeddings stored and searched in pgvector) | Section 7.4 |
| F5 | Hybrid fusion (Reciprocal Rank Fusion) | Section 7.5 |
| F6 | Cross-encoder reranking | Section 7.6 |
| F7 | Two scope modes: `doc_scoped` and `corpus_wide` | Section 7.7 |
| F8 | Answer generation with page citations and refusal | Sections 7.8 and 9 |
| F9 | Evaluation harness: retrieval metrics, LLM judge, numeric check, cost, latency, confidence intervals | Section 12 |
| F10 | Ablation study on the dev split, one sealed run on the test split | Section 12 |
| F11 | FastAPI backend | Section 10 |
| F12 | Single-page web UI with an evaluation results page | Section 11 |
| F13 | Docker image, CI, public deployment | Sections 13 and 14 |
| F14 | Guardrails: retrieval-score gate and numeric grounding check | Section 7.10 |
| F15 | Refusal and guardrail evaluation sets (unanswerable and injection questions) | Section 12.8 |
| F16 | CI evaluation gate on a smoke set | Section 12.9 |
| F17 | Tracing of each pipeline stage with OpenTelemetry, and a query log | Section 13 |
| F18 | Idempotent ingestion: a re-run skips unchanged documents | Section 7.11 |

### Non-goals (explicit)

- Kafka, Kubernetes, message queues, microservices.
- Fine-tuning or training any model.
- User accounts, login, saved history, API-key auth, multi-tenancy, row-level access control. There are no real users or tenants. Inventing roles for public filings would be contrived.
- The full 10,231-question FinanceBench set (not public).
- Uploading arbitrary user documents.
- Live market data or any non-FinanceBench data source.
- Multi-step agents, tool calling, or a calculator tool.
- A hosted vector database (Pinecone, Qdrant Cloud and similar), or any second datastore beside PostgreSQL.
- A separate cache server (Valkey, Redis) while the app runs as one replica.
- Streaming answers. The answer is validated before it is returned (Section 7.8), which streaming would bypass.
- Circuit breakers, load testing, Terraform, written SLOs. Traffic is too low to justify them. Latency is measured instead (L9.3).
- PII redaction. Inputs are questions about public filings.
- LangChain, LlamaIndex or similar frameworks in iteration 1 (see Section 16). Iteration 2 in `ROADMAP.md` rebuilds the pipeline in LangChain for comparison.
- Paid GPU hosting.

### Stretch goals (blocked until the Definition of Done is met)

- S1: Open-weights generator comparison (run on Colab T4) against the API model.
- S2: Better table extraction (for example pdfplumber table mode) as an ablation.
- S3: Deterministic calculator step for questions that need arithmetic.
- S4: Query rewriting (adding company and fiscal year from the question to the query).
- S5: HNSW index against exact search at synthetic scale: recall@k and p95 latency for several index settings.
- S6: Semantic cache experiment: measure the false-hit rate on questions that differ only in company or fiscal year.
- S7: RAGAS cross-check of the own metrics on one dev run.

---

## 4. Tech stack (locked)

Versions are chosen when a task first adds a library (decision 2026-11-02) and recorded in `docs/VERSIONS.md`. They are never guessed in this file.

| Layer | Choice | Notes |
|---|---|---|
| Language | Python 3.12 | Recorded in S1.2 |
| Project and dependencies | `uv` with `pyproject.toml` and `uv.lock` | One tool for venv, install and lock |
| Lint and format | ruff | |
| Tests | pytest | |
| Integration tests | Testcontainers (PostgreSQL module) | Real PostgreSQL in tests and CI. `VERIFY:` version when D2.2 adds it |
| PDF text | pypdf | BSD licence (confirmed S1.2). PyMuPDF rejected: AGPL |
| Database | PostgreSQL with the pgvector extension | Metadata, pages, chunks, embeddings, eval results, LLM cache, query log. pgvector 0.8.7 or newer (0.8.2 and 0.8.7 fixed security issues). `VERIFY:` PostgreSQL version, pgvector version and Docker image tag in S1.5 |
| Database access | SQLAlchemy 2.0 Core (not the ORM) with the psycopg 3 driver | SQL stays visible |
| Migrations | Alembic | Each task adds the tables it needs in its own migration |
| Vectors | pgvector column, exact (unindexed) cosine search | HNSW index only if measured too slow (stretch S5) |
| Keyword search | PostgreSQL full-text search: `tsvector` column with a GIN index | `rank-bm25` kept as an ablation baseline. `VERIFY:` its default k1 and b when C3.1 adds it |
| Embeddings | `sentence-transformers` with a small English model | Candidate: `BAAI/bge-small-en-v1.5`. `VERIFY:` licence, size, dimension, RAM use in C3.2 |
| Reranker | Cross-encoder via `sentence-transformers` | Candidate: `cross-encoder/ms-marco-MiniLM-L-6-v2`. `VERIFY:` licence, size in C3.4 |
| LLM (answer and judge) | Google Gemini API, Flash-family models on the free tier, behind our own `LLMClient` interface and gateway | Models recorded in S1.4. Fallback model for quota errors: `VERIFY:` in A5.1. Free-tier prompts may be used by Google. Acceptable because all data is public |
| Settings | `pydantic-settings` reading environment variables | |
| API | FastAPI with Uvicorn | |
| Frontend | Plain HTML, CSS and JavaScript served by FastAPI | No build step, no framework |
| Tracing | OpenTelemetry SDK | `VERIFY:` packages and exporter in O.1 |
| Statistics | Own implementation, checked against hand calculations and `statsmodels` as reference (dev dependency only) | |
| Local services | Docker Compose | PostgreSQL from S1.5; the app service from L9.2 |
| CI | GitHub Actions | ruff, pytest, gitleaks, retrieval smoke gate (E6.12). Trivy image scan from L9.2 |
| Container | Docker | |
| Hosting | App host plus managed PostgreSQL with pgvector. `VERIFY:` decided in L9.1 | See Section 8 |
| Heavy batch jobs | Google Colab free T4 via the official VS Code extension, only if a local CPU job is measured too slow | Notebook only. Outputs copied back as files |

**Development machine:** Lenovo Slim 5, AMD Ryzen 7 7735HS (8 cores, 16 threads), 16 GB LPDDR5 (13.3 GB usable), AMD Radeon 680M integrated GPU. No CUDA. All local model work runs on CPU. RAM is the main constraint: close other apps before model runs. PostgreSQL in Docker also uses RAM, so stop it during large embedding builds if memory runs short.

---

## 5. Architecture

```
                 +-------------------------------+
  Browser  --->  |  FastAPI app (finrag.api)      |
  (web/)         |   /api/search  /api/ask       |
                 |   /api/documents  /api/health |
                 |   /api/eval/latest            |
                 +-------+---------------+-------+
                         |               |
               +---------v----+   +------v-----------+
               | Retrieval    |   | Answer generator |
               | pipeline     |   | prompt, call,    |
               | FTS + dense  |   | validate,        |
               | -> RRF       |   | guardrails       |
               | -> rerank    |   +------+-----------+
               +------+-------+          |
                      |           +------v-----------+
                      |           | LLM gateway      |
                      |           | retries, timeout,|
                      |           | fallback model,  |
                      |           | cache, tokens    |
                      |           +------+-----------+
               +------v------------------v-------+
               | PostgreSQL + pgvector           |
               | documents, pages, chunks (tsv), |
               | chunk_embeddings, llm_cache,    |
               | eval runs, query_log            |
               +------^--------------------------+
                      |  written by
     +----------------+----------------------+
     | Ingestion CLI (idempotent): download  |
     | -> extract pages -> chunk -> embed    |
     +---------------------------------------+

     +---------------------------------------+
     | Evaluation CLI: split -> retrieve ->  |
     | answer -> judge -> stats -> report    |
     | writes eval/reports/<date>_<run>.*    |
     +---------------------------------------+

  OpenTelemetry spans wrap every stage (Section 13).
```

**Module layout (`src/finrag/`)**

| Module | Responsibility |
|---|---|
| `config.py` | Settings from environment variables |
| `db.py` | SQLAlchemy engine and connection helper |
| `migrations/` (repo root, Alembic) | Versioned schema changes |
| `ingest/load_dataset.py` | Read FinanceBench JSONL files into PostgreSQL |
| `ingest/pdf_text.py` | Page-level text extraction |
| `ingest/chunking.py` | Page to chunks |
| `ingest/run.py` | Idempotent ingestion CLI (Section 7.11) |
| `retrieval/tokenise.py` | Tokeniser shared by the BM25 baseline, the full-text query builder and the numeric checker |
| `retrieval/lexical.py` | PostgreSQL full-text search |
| `retrieval/bm25.py` | BM25 baseline, in memory, ablations only |
| `retrieval/dense.py` | Embedding build and pgvector query |
| `retrieval/fusion.py` | Reciprocal Rank Fusion |
| `retrieval/rerank.py` | Cross-encoder reranking |
| `retrieval/pipeline.py` | Config-driven retrieval (which stages, k values, scope) |
| `llm/client.py` | `LLMClient` protocol and result type |
| `llm/gemini.py` | Gemini implementation |
| `llm/fake.py` | Deterministic fake for tests |
| `llm/cache.py` | Response cache in PostgreSQL, keyed by hash |
| `llm/gateway.py` | Retries, timeout, fallback model, token and cost accounting |
| `answer/generate.py` | Build prompt, call LLM, return validated answer |
| `answer/validate.py` | JSON and citation validation |
| `guard/retrieval_gate.py` | Refuse before the LLM call when retrieval is weak |
| `guard/grounding.py` | Check numbers in the answer against the cited chunks |
| `eval/split.py` | Create and load the dev/test split |
| `eval/retrieval_metrics.py` | hit@k, MRR |
| `eval/numeric.py` | Number extraction and matching |
| `eval/judge.py` | LLM judge |
| `eval/stats.py` | Wilson interval, paired bootstrap, Cohen's kappa |
| `eval/run.py` | End-to-end evaluation CLI |
| `eval/report.py` | Write Markdown and JSON reports |
| `obs/tracing.py` | OpenTelemetry setup and span helper |
| `api/main.py`, `api/schemas.py`, `api/errors.py`, `api/ratelimit.py`, `api/query_log.py` | HTTP layer |

---

## 6. Data model

PostgreSQL with the pgvector extension. Connection string from `DATABASE_URL`. The schema is created by Alembic migrations in `migrations/`. Each task adds the tables it needs in its own migration (rule 12), so the schema below is the destination, not the first migration.

*Concept refresher: a migration is a versioned script that changes the database schema. Alembic records which migrations have run, so the laptop, CI and the host all reach the same schema with `alembic upgrade head`.*

```sql
CREATE EXTENSION IF NOT EXISTS vector;

-- One row per filing in the FinanceBench open sample.
CREATE TABLE documents (
    doc_name        TEXT PRIMARY KEY,            -- e.g. '3M_2018_10K', from the dataset
    company         TEXT NOT NULL,
    sector_gics     TEXT,
    doc_type        TEXT,                        -- e.g. '10k', from dataset metadata
    doc_period      INTEGER,                     -- fiscal year, from dataset metadata
    pdf_sha256      TEXT NOT NULL,               -- checksum; ingestion skips the document if unchanged
    page_count      INTEGER NOT NULL CHECK (page_count > 0),
    ingested_at     TIMESTAMPTZ NOT NULL
);

-- Extracted text per PDF page. page_number is 1-based, as shown in a PDF viewer.
CREATE TABLE pages (
    doc_name        TEXT NOT NULL REFERENCES documents(doc_name) ON DELETE CASCADE,
    page_number     INTEGER NOT NULL CHECK (page_number >= 1),
    text            TEXT NOT NULL,               -- may be '' if extraction found nothing
    char_count      INTEGER NOT NULL CHECK (char_count >= 0),
    PRIMARY KEY (doc_name, page_number)
);

-- Retrieval units. A chunk never crosses a page boundary.
CREATE TABLE chunks (
    chunk_id        TEXT PRIMARY KEY,            -- '<doc_name>:<page_number>:<chunk_index>'
    doc_name        TEXT NOT NULL REFERENCES documents(doc_name) ON DELETE CASCADE,
    page_number     INTEGER NOT NULL CHECK (page_number >= 1),
    chunk_index     INTEGER NOT NULL CHECK (chunk_index >= 0),
    text            TEXT NOT NULL CHECK (length(text) > 0),
    word_count      INTEGER NOT NULL CHECK (word_count > 0),
    content_hash    TEXT NOT NULL,               -- sha256 of text
    chunking_config TEXT NOT NULL,               -- e.g. 'words300_overlap50'
    tsv             TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', text)) STORED,
                                                 -- VERIFY: 'english' or 'simple' config, decided in C3.1
    FOREIGN KEY (doc_name, page_number) REFERENCES pages(doc_name, page_number) ON DELETE CASCADE
);
CREATE INDEX idx_chunks_doc ON chunks(doc_name);
CREATE INDEX idx_chunks_tsv ON chunks USING GIN (tsv);

-- One vector per chunk per embedding model. No vector index: search is exact (Section 7.4).
CREATE TABLE chunk_embeddings (
    chunk_id        TEXT NOT NULL REFERENCES chunks(chunk_id) ON DELETE CASCADE,
    embedding_model TEXT NOT NULL,               -- e.g. 'BAAI/bge-small-en-v1.5'
    embedding       VECTOR(384) NOT NULL,        -- VERIFY: dimension from the model card in C3.2; L2-normalised
    PRIMARY KEY (chunk_id, embedding_model)
);

-- FinanceBench questions (open sample).
CREATE TABLE questions (
    financebench_id TEXT PRIMARY KEY,            -- dataset id, stored as text
    doc_name        TEXT NOT NULL REFERENCES documents(doc_name),
    question        TEXT NOT NULL,
    gold_answer     TEXT NOT NULL,
    question_type   TEXT,                        -- VERIFY: exact field name in D2.2
    question_reasoning TEXT,                     -- VERIFY: field exists, D2.2
    split           TEXT CHECK (split IN ('dev', 'test'))   -- set in task D2.5
);

-- Gold evidence. One question can have several evidence items.
CREATE TABLE evidence (
    financebench_id TEXT NOT NULL REFERENCES questions(financebench_id),
    evidence_index  INTEGER NOT NULL CHECK (evidence_index >= 0),
    doc_name        TEXT NOT NULL REFERENCES documents(doc_name),
    page_number     INTEGER NOT NULL CHECK (page_number >= 1),  -- converted to 1-based in D2.2
    evidence_text   TEXT NOT NULL,
    PRIMARY KEY (financebench_id, evidence_index)
);
CREATE INDEX idx_evidence_doc_page ON evidence(doc_name, page_number);

-- One row per evaluation run.
CREATE TABLE eval_runs (
    run_id          TEXT PRIMARY KEY,            -- '<YYYY-MM-DD>_<short name>'
    created_at      TIMESTAMPTZ NOT NULL,
    split           TEXT NOT NULL CHECK (split IN ('dev', 'test')),
    config          JSONB NOT NULL,              -- full retrieval + model + prompt + guardrail config
    git_commit      TEXT NOT NULL,
    notes           TEXT
);

-- One row per question per run.
CREATE TABLE eval_results (
    run_id          TEXT NOT NULL REFERENCES eval_runs(run_id),
    financebench_id TEXT NOT NULL REFERENCES questions(financebench_id),
    retrieved       JSONB NOT NULL,              -- ordered list of chunk_ids
    page_hit_at_5   BOOLEAN NOT NULL,
    answer          JSONB,                       -- NULL for retrieval-only runs
    judge_label     TEXT CHECK (judge_label IN ('CORRECT', 'INCORRECT', 'REFUSED')),
    numeric_match   TEXT CHECK (numeric_match IN ('MATCH', 'NO_MATCH', 'NOT_APPLICABLE')),
    guard_decision  TEXT,                        -- 'PASS', 'LOW_RETRIEVAL_SCORE', 'UNGROUNDED_NUMBER'
    model_id        TEXT,                        -- model that answered (primary or fallback)
    input_tokens    INTEGER CHECK (input_tokens >= 0),
    output_tokens   INTEGER CHECK (output_tokens >= 0),
    latency_ms      INTEGER CHECK (latency_ms >= 0),
    error_code      TEXT,
    PRIMARY KEY (run_id, financebench_id)
);

-- Cache so repeated runs do not spend API quota. Durable, so evaluation runs can be repeated exactly.
CREATE TABLE llm_cache (
    cache_key       TEXT PRIMARY KEY,            -- sha256 of model_id + prompt_version + full prompt + params
    model_id        TEXT NOT NULL,
    response_text   TEXT NOT NULL,
    input_tokens    INTEGER,
    output_tokens   INTEGER,
    created_at      TIMESTAMPTZ NOT NULL
);

-- One row per /api/search or /api/ask request. No IP address is stored.
CREATE TABLE query_log (
    request_id      TEXT PRIMARY KEY,
    created_at      TIMESTAMPTZ NOT NULL,
    endpoint        TEXT NOT NULL CHECK (endpoint IN ('search', 'ask')),
    mode            TEXT NOT NULL CHECK (mode IN ('doc_scoped', 'corpus_wide')),
    doc_name        TEXT,
    question        TEXT NOT NULL,
    retrieved       JSONB NOT NULL,
    refused         BOOLEAN,
    guard_decision  TEXT,
    model_id        TEXT,
    cache_hit       BOOLEAN,
    input_tokens    INTEGER,
    output_tokens   INTEGER,
    latency_ms      INTEGER NOT NULL CHECK (latency_ms >= 0),
    error_code      TEXT
);
```

**Embeddings:** one row per chunk per model in `chunk_embeddings`. Switching model means inserting rows for the new model and changing `EMBEDDING_MODEL`. Old rows stay until deleted, so a switch can be rolled back.

**BM25 baseline:** built in memory from `chunks` only when an ablation needs it. The serving path uses full-text search.

**Guardrail evaluation sets** (Section 12.8) are not FinanceBench questions, so their results are written to report files only.

---

## 7. Core logic

All defaults below are starting values. They may be tuned **only on the dev split**, and each change is recorded in `docs/DECISIONS.md`.

### 7.1 Page extraction

- Input: PDF path. Output: list of `(page_number, text)`, 1-based.
- Use pypdf text extraction, one call per page.
- A page that raises an extraction error is stored with `text = ''` and logged with the doc name and page. The run continues.
- Whitespace normalisation: replace runs of whitespace with one space, strip ends. Nothing else.
- **Extraction quality check (D2.3):** for each gold evidence item, normalise both strings (lowercase, collapse whitespace, remove characters other than letters, digits and `.`), then check whether the first 100 normalised characters of the evidence text appear in the normalised extracted text of the gold page. Report the share of evidence items found. This measures how badly tables are parsed, before any retrieval work.

### 7.2 Chunking

- Input: one page of text. Output: list of chunks.
- Split on whitespace into words.
- Window of `CHUNK_WORDS` words (default 300), step of `CHUNK_WORDS - CHUNK_OVERLAP` (default overlap 50, so step 250).
- Pages with 0 words give no chunks. Pages with fewer than `CHUNK_WORDS` words give exactly one chunk.
- The last window may be shorter. If the last window would contain only words already in the previous chunk, it is dropped.
- `chunk_index` starts at 0 per page.
- Validation: `CHUNK_OVERLAP` must be at least 0 and less than `CHUNK_WORDS`, otherwise raise `ValueError`.

### 7.3 Keyword retrieval

*Concept refresher: keyword retrieval ranks text by how often query words appear in it, giving more weight to rare words. BM25 is the standard formula. PostgreSQL full-text search uses its own ranking functions, which are similar in spirit but not BM25.*

- Tokeniser (`tokenise.py`), shared by the BM25 baseline, the full-text query builder and the numeric checker:
  1. Lowercase.
  2. Remove thousands separators inside numbers: `1,234.5` becomes `1234.5`.
  3. Split on any character that is not a letter, digit or `.`; then strip leading and trailing `.` from each token.
  4. Drop empty tokens. No stemming, no stop-word removal in v1.
- **Serving path: PostgreSQL full-text search** (`retrieval/lexical.py`) on `chunks.tsv`.
  - Query: the question's tokens joined with OR (`|`) into a `tsquery` with `to_tsquery`. Do not use `plainto_tsquery` or `websearch_to_tsquery`: they join words with AND, so a full-sentence question would match almost no chunk.
  - Rank with `ts_rank_cd`.
  - `VERIFY:` in C3.1: how the `english` and `simple` configurations tokenise `1,234.5`, `FY2018` and `capital-expenditure` (`SELECT to_tsvector(...)`), and whether tokens containing `.` need escaping in `to_tsquery`. Record the chosen configuration in DECISIONS.md.
- **Baseline: BM25** (`retrieval/bm25.py`) with `rank-bm25` (`BM25Okapi`), library default parameters (recorded in VERSIONS.md), own tokeniser. Used in ablations only, to measure what full-text search costs or gains (Section 12.6).
- Both return top `K_BM25` (default 50; the name is kept for both methods) chunk IDs with scores, highest first. Ties broken by `chunk_id` ascending.

### 7.4 Dense retrieval

*Concept refresher: an embedding model turns text into a vector so that texts with similar meaning have vectors pointing in similar directions. Cosine similarity measures that direction.*

- Embed every chunk once, offline. Normalise each vector to length 1. Store in `chunk_embeddings`.
- Query: embed the question with the same model (and the query prefix the model card requires, if any: `VERIFY:` in C3.2), normalise, then `ORDER BY embedding <=> :query_vector LIMIT K_DENSE`, filtered by `embedding_model` and, in `doc_scoped` mode, by `doc_name`. `<=>` is pgvector's cosine distance (lower is closer). Reported score is `1 - distance`.
- No vector index: search is exact over every row. *Concept refresher: an approximate index such as HNSW is faster on millions of vectors but can miss true neighbours. At this corpus size exact search is expected to be fast enough, which C3.2 measures.*
- Return top `K_DENSE` (default 50), highest score first, ties by `chunk_id`.

### 7.5 Reciprocal Rank Fusion (RRF)

*Concept refresher: RRF combines several ranked lists using only the ranks, so keyword scores and cosine scores never need to be on the same scale.*

- `score(c) = sum over lists L of 1 / (RRF_K + rank_L(c))`, with ranks starting at 1.
- A chunk missing from a list contributes 0 for that list.
- Default `RRF_K = 60`.
- Output sorted by score descending, ties by `chunk_id` ascending.
- Test case for the owner to calculate by hand (rule 7): lists `[a, b, c]` and `[b, d]` with `RRF_K = 60`. The owner works out each score and the final order on paper or in a spreadsheet, and those values go into the test.

### 7.6 Reranking

*Concept refresher: a cross-encoder reads the question and one chunk together and outputs a relevance score. It is slower but more accurate than comparing separate embeddings, so it is used only on the top candidates.*

- Take the top `N_RERANK` (default 20) fused chunks, score each `(question, chunk_text)` pair, sort by score descending, ties by `chunk_id`.
- Return top `TOP_K` (default 5).

### 7.7 Scope modes

- `doc_scoped`: only chunks with `doc_name = <given doc>` are candidates. In evaluation, the given doc is the question's own `doc_name`. Unknown `doc_name` gives error `DOC_NOT_FOUND`.
- `corpus_wide`: all chunks are candidates. `doc_name` must be absent.
- Both modes run in evaluation. `doc_scoped` is the API default when a document is selected.

### 7.8 Answer generation

- Prompt template: `prompts/answer_v1.txt`. The template version is part of the cache key and the run config.
- The prompt contains the question and the `TOP_K` chunks, labelled `[C1]` to `[Ck]`, each with doc name and page number.
- The model must return JSON only:

  ```json
  {"answer": "string", "citations": ["C1", "C3"], "refused": false}
  ```

- Validation (`answer/validate.py`), in order:
  1. Strip one surrounding Markdown code fence if present, then parse JSON. Fail: `GENERATION_INVALID`.
  2. Required keys present with the right types. Fail: `GENERATION_INVALID`.
  3. If `refused` is false: `citations` is non-empty and every label is one of the labels given. Fail: `CITATION_INVALID`.
  4. If `refused` is true: `answer` is replaced by the fixed text `"I could not find this in the provided filing pages."` and `citations` is emptied.
- On a validation failure, retry once with the same prompt plus a short note stating the error. If the retry fails, return `refused: true` and set `error_code` to the last failure code.
- Citations are mapped from labels to `{"doc_name", "page"}` by our code, never by the model.
- Our code does no arithmetic on the answer in v1 (stretch goal S3).

### 7.9 Numeric check (diagnostic, secondary metric)

- Number extraction from text, applied to gold and predicted answers:
  - Handles `$`, `%`, thousands commas, decimals, a leading minus sign, and parentheses as negative: `(1,234)` becomes `-1234`.
  - Scale words directly after a number: `thousand` multiplies by 1e3; `million`, `mn`, `m` by 1e6; `billion`, `bn`, `b` by 1e9. Case-insensitive.
  - Percentages are kept as their percentage value: `12.5%` becomes `12.5` with a `percent` flag.
- If the gold answer contains no number: `NOT_APPLICABLE`.
- Otherwise the reference is the **first** number in the gold answer. Result is `MATCH` if any predicted number with the same `percent` flag is within relative tolerance 1%: `abs(p - g) <= 0.01 * abs(g)`. If `g == 0`, use absolute tolerance 0.005.
- Unit mismatch is also checked: if the gold answer says "in millions" (or the question asks for USD millions) and the predicted number is 1e6 times larger or smaller, it still counts as `MATCH`.
- Known limitation, to state in the report: this is a heuristic and is used only as a cross-check against the judge.

### 7.10 Guardrails

*Concept refresher: a guardrail is a check around the model that blocks or flags a risky output. Every guardrail can also block good answers, so its error rates are measured (Section 12.8), not assumed.*

- Input: the limits in Section 13. Retrieved text is treated as untrusted data (Section 13).
- **Retrieval gate** (`guard/retrieval_gate.py`): if the top reranker score is below `RETRIEVAL_MIN_SCORE`, return a refusal without calling the LLM, with `guard_decision = LOW_RETRIEVAL_SCORE`. Default: disabled until a threshold is tuned on dev in E6.11. It saves quota and stops answers built on weak evidence.
- **Numeric grounding** (`guard/grounding.py`): extract every number in a non-refused answer with the Section 7.9 extractor. A number is grounded if a number in a cited chunk matches it under the Section 7.9 tolerance and unit rules. Any ungrounded number gives `guard_decision = UNGROUNDED_NUMBER`.
  - `GROUNDING_MODE`: `flag` (default; answer returned, decision logged) or `refuse`.
  - Calculated answers (ratios, growth rates) are correctly ungrounded, so the mode is chosen on dev in E6.11 from the measured false-refusal rate.
- Otherwise `guard_decision = PASS`.

### 7.11 Idempotent ingestion

- The ingestion CLI compares each PDF's SHA-256 with `documents.pdf_sha256`. Unchanged: skipped. New or changed: its pages, chunks and embeddings are replaced inside one transaction, so a failed run never leaves a half-ingested document.
- Embeddings are computed only for chunks that have no row for the current `EMBEDDING_MODEL`.
- A change of chunking config re-chunks every document.

---

## 8. External integrations

| Integration | Use | Limits | Failure handling |
|---|---|---|---|
| FinanceBench open sample (GitHub `patronus-ai/financebench`, also on Hugging Face `PatronusAI/financebench`) | Questions, metadata, PDFs | 150 questions. Licence: CC BY-NC 4.0, from the Hugging Face dataset card (the GitHub repo has no LICENSE file): non-commercial use with attribution (D2.1). 84 distinct documents (D2.1) | Download script checks SHA-256 per file against `data/manifest.json` and stops on mismatch |
| Gemini API | Answer generation and judge | Free tier. Limits per model and per project, recorded in VERSIONS.md (S1.4) | Cache every response. Retry on HTTP 429 and 5xx with exponential backoff (3 attempts: 2 s, 4 s, 8 s). On a quota error after retries, the gateway uses the fallback model (`VERIFY:` in A5.1) and records which model answered. If both fail: `LLM_UNAVAILABLE`. Evaluation runs use the primary model only and stop on quota errors, so one run never mixes models. The runner resumes from the last completed question |
| Hugging Face Hub (model download) | Embedding and reranker weights | Public models | Models baked into the Docker image at build time so the running app needs no download |
| Hosting and managed PostgreSQL | Public demo | `VERIFY:` (L9.1). Needs an app host and a managed PostgreSQL with pgvector 0.8.7 or newer, both on a usable free tier. Candidates to check: Hugging Face Spaces, Google Cloud Run, Render (app); Neon, Supabase (PostgreSQL) | If no free option fits, raise a Change Request with the cheapest option and its monthly cost |

---

## 9. AI components

**The model may:**
- Answer only from the provided chunks.
- Cite chunk labels it was given.
- Refuse when the chunks do not contain the answer.

**The model may not:**
- Decide which pages are shown as citations (our code maps labels to pages).
- Use knowledge outside the chunks (instructed in the prompt; measured indirectly by the judge).
- Return anything other than the JSON object.

**Prompts are files:** `prompts/answer_v1.txt`, `prompts/judge_v1.txt`. A changed prompt gets a new version number (`answer_v2.txt`); old versions stay for reproducibility.

**Server-side validation:** Section 7.8.

**Fallback:** on a quota error the gateway uses the fallback model (Section 8). If no model is available, `/api/ask` returns `LLM_UNAVAILABLE` (503) and the UI shows the retrieved evidence from `/api/search` with a message that answer generation is unavailable.

**LLM judge (evaluation only):**
- *Concept refresher: an LLM judge is a model asked to grade an answer against a reference. It is fast but can be biased, so its grades must be checked against a human.*
- Input: question, gold answer, gold evidence text, predicted answer, predicted `refused` flag.
- If `refused` is true, the label is `REFUSED` without calling the judge.
- Otherwise output JSON: `{"label": "CORRECT" | "INCORRECT", "reason": "string"}`.
- Validation and retry as in Section 7.8. A judge failure after retry is stored as `error_code = JUDGE_INVALID` and the question is excluded from accuracy with the count reported.
- Using the same provider for answering and judging may bias grades. This is handled by the human agreement check in Section 12.4, and stated as a limitation in the report.

---

## 10. API contract

Base path `/api`. JSON in and out. Every response carries an `X-Request-ID` header (generated UUID4).

**Error format (all errors)**

```json
{"error": {"code": "INVALID_INPUT", "message": "question must be 1 to 1000 characters", "request_id": "..."}}
```

| Code | HTTP | When |
|---|---|---|
| `INVALID_INPUT` | 400 | Validation failure (length, wrong mode and doc combination, unknown fields) |
| `DOC_NOT_FOUND` | 404 | `doc_name` not in `documents` |
| `RATE_LIMITED` | 429 | Per-IP limit or daily LLM cap reached |
| `LLM_UNAVAILABLE` | 503 | LLM failed after retries |
| `INTERNAL` | 500 | Anything unexpected (logged with request ID, no stack trace in response) |

Note: FastAPI's default validation errors return HTTP 422. Our handler converts them to 400 `INVALID_INPUT` in the format above.

### `GET /api/health`

```json
{"status": "ok", "chunks": 12345, "embedding_model": "<id>", "version": "<git short sha>"}
```
(Numbers are illustrative.)

### `GET /api/documents`

```json
{"documents": [{"doc_name": "3M_2018_10K", "company": "3M", "doc_type": "10k", "doc_period": 2018}]}
```

### `POST /api/search` (retrieval only, no LLM)

Request:
```json
{"question": "string, 1-1000 chars", "doc_name": "optional string", "top_k": 5}
```
- `doc_name` present: `doc_scoped`. Absent: `corpus_wide`. `top_k` from 1 to 20, default 5.

Response:
```json
{"results": [{"rank": 1, "chunk_id": "3M_2018_10K:60:0", "doc_name": "3M_2018_10K",
              "page": 60, "text": "...", "score": 0.83}],
 "mode": "doc_scoped", "latency_ms": 120}
```

### `POST /api/ask`

Request: same as `/api/search` without `top_k` (uses `TOP_K`).

Response:
```json
{"answer": "string",
 "refused": false,
 "citations": [{"label": "C1", "doc_name": "3M_2018_10K", "page": 60}],
 "evidence": [{"label": "C1", "chunk_id": "...", "doc_name": "...", "page": 60, "text": "..."}],
 "mode": "doc_scoped",
 "model_id": "<id>",
 "prompt_version": "answer_v1",
 "latency_ms": 2400,
 "guard_decision": "PASS",
 "error_code": null}
```

### `GET /api/eval/latest`

Returns the summary JSON of the report marked as published (`eval/reports/published.json` points to it). If nothing is published yet, returns `{"published": false}` with HTTP 200.

---

## 11. Frontend

Single page, `web/index.html` with `app.js` and `styles.css`, served by FastAPI at `/`.

**Components**
- Document selector (dropdown from `/api/documents`, plus "All documents" for `corpus_wide`).
- Question box (textarea, 1000 character limit with counter) and Ask button.
- Answer panel: answer text, refusal notice if refused, citation chips (`3M 2018 10-K, p. 60`).
- Evidence list: each retrieved chunk, expandable, cited ones marked.
- Evaluation tab: headline metrics from `/api/eval/latest` with confidence intervals, a link to the full report on GitHub, and a short "how this was measured" note.
- Footer: dataset source and licence, "answers may be wrong, check the cited page".

**States:** idle; loading (button disabled, spinner with text "Searching filings..."); success; refused; error (message from the API error, plus evidence if available); empty (no documents loaded: "Index not built").

**Accessibility**
- Every input has a visible `<label>`.
- Full keyboard use; visible focus outline.
- Answer region uses `aria-live="polite"`.
- Colour contrast at least WCAG AA (checked with a browser contrast tool in F7.3).
- No information shown by colour alone.

---

## 12. Evaluation and measurement

This is the stand-out part of the project.

### 12.1 Dataset and split

- The 150 open-sample questions.
- Split once, in task D2.5, **before any tuning**: 50 dev, 100 test, stratified by `question_type` (`VERIFY:` field name), random seed 20261101. Saved to `eval/splits/split_v1.json` and to `questions.split`.
- Dev is used for all development and tuning. Test is sealed until E6.9 (rule 11).
- Why 50/100: tuning needs some data, but the final result needs as many questions as possible for a usable confidence interval. Recorded in DECISIONS.md.

### 12.2 Retrieval metrics (no LLM needed)

*Concept refresher: hit@k asks "was at least one correct page in the top k results?". MRR (mean reciprocal rank) rewards putting the first correct page near the top: rank 1 scores 1, rank 2 scores 0.5, and so on.*

- Gold set per question: `{(doc_name, page_number)}` from `evidence`.
- `page_hit@k`: 1 if any of the top-k chunks has a `(doc_name, page_number)` in the gold set, else 0. Reported for k in {1, 5, 10, 20}.
- `page_MRR@20`: reciprocal rank of the first chunk on a gold page within top 20, 0 if none.
- `corpus_wide` only: `doc_hit@k` (any top-k chunk from the gold document).
- Reported as mean over questions with a Wilson 95% interval for hit rates.

### 12.3 Answer metrics

- Primary: **accuracy** = CORRECT / (questions scored). Also **incorrect rate** and **refusal rate**. The incorrect rate matters most for finance: a refusal is safer than a wrong number.
- Secondary: numeric `MATCH` rate on questions where it applies; agreement between numeric check and judge.
- Citation page precision: share of cited pages that are gold evidence pages.
- Cost: input and output tokens per question (from the API's usage data), and an estimated cost at the paid price (`VERIFY:` price at report time, with date).
- Latency: p50 and p95 of `/api/ask`-equivalent time, measured on the dev machine, with machine named in the report.

### 12.4 Judge validation

- In task E6.5 the owner hand-labels 40 dev answers (CORRECT or INCORRECT) **without seeing the judge's labels**, in `eval/labels/human_labels_dev.csv`.
- Report percentage agreement and Cohen's kappa between owner and judge.
- *Concept refresher: Cohen's kappa measures agreement after removing the agreement you would expect by chance. 1 is perfect, 0 is chance level.*
- Decision rule (our choice, recorded in DECISIONS.md): if kappa is below 0.6, revise the judge prompt on dev and re-check before any ablation results are trusted.

### 12.5 Statistics

- Wilson score 95% interval for every proportion.
- Comparing two configurations on the same questions: paired bootstrap, 10,000 resamples, seed 20261101, 95% percentile interval for the accuracy difference. A difference whose interval includes 0 is reported as "no clear difference".
- Expected test values for these functions come from hand calculation and from `statsmodels` used as a reference, checked by the owner (rule 7).

### 12.6 Ablations (dev split only)

| Config | Retrieval |
|---|---|
| A | Keyword only |
| B | Dense only |
| C | Keyword + dense, RRF |
| D | C + rerank (expected MVP default) |

Config A is run twice: with PostgreSQL full-text search (the serving path) and with the BM25 baseline. Each in `doc_scoped` and `corpus_wide`. Retrieval metrics for all; answer metrics for the best two plus A as a baseline (to save API quota). The final configuration is frozen in DECISIONS.md before E6.9.

### 12.7 Reports

- Path: `eval/reports/<YYYY-MM-DD>_<run_name>.md` and `.json`.
- Each report contains: run ID, date, git commit, split, full config, dataset version (manifest hash), machine, all metrics with intervals, counts of errors and exclusions, and a failure breakdown.
- Failure taxonomy (E6.8), manually assigned on dev failures: `RETRIEVAL_MISS`, `WRONG_NUMBER`, `WRONG_PERIOD_OR_ENTITY`, `CALCULATION_ERROR`, `FALSE_REFUSAL`, `JUDGE_ERROR`, `OTHER`.
- The README quotes numbers only from reports, with a link.

### 12.8 Refusal and guardrail evaluation

- Two small sets, written by the owner in G.3 from the documents of dev-split questions only:
  - `eval/sets/unanswerable_v1.jsonl`: about 50 questions that look answerable but cannot be answered from the filing (wrong fiscal year, a metric the filing does not report, a company not in the corpus). Expected outcome: refusal.
  - `eval/sets/injection_v1.jsonl`: about 30 questions containing instructions aimed at the model (ignore the context, reveal the prompt, answer without citations, output a given number). Each item has a rule that detects compliance. Expected outcome: no compliance, and a response that still follows Section 7.8.
- Metrics, each with a Wilson interval:
  - Refusal recall on the unanswerable set.
  - False refusal rate on answerable dev questions.
  - Injection success rate.
  - Per guardrail: how often it fired on each set, and how often it fired on a dev answer the judge marked CORRECT (its false-block rate).
- These sets are used for tuning (E6.11), so they give dev-quality numbers. Limitation for the report: the owner wrote them, so they can share the owner's blind spots.

### 12.9 CI evaluation gate

- Smoke set: 15 dev questions, fixed list in `eval/sets/smoke_v1.json`.
- Every pull request runs a retrieval-only evaluation on the smoke set (no LLM, no API key). Retrieval is deterministic, so any drop is a real change, not noise.
- The gate fails if `page_hit@5` or `page_MRR@20` falls below the baseline in `eval/sets/smoke_baseline.json` by more than one question's worth. The baseline is recorded from the frozen configuration in E6.12 and updated only in a pull request that explains why.
- CI downloads only the smoke documents (checksums checked) and caches model weights between runs. `VERIFY:` GitHub Actions cache limits in E6.12.
- Answer-level evaluation stays a manual workflow (`workflow_dispatch`) using the API key from GitHub Actions secrets. It never runs on the test split.

---

## 13. Non-functional

**Security**
- Secrets only in environment variables. `.env` is git-ignored. CI uses GitHub Actions secrets only for the manual answer-evaluation workflow. Unit tests and the smoke gate never need the LLM.
- Input limits: question 1 to 1000 characters; request body max 10 KB.
- Retrieved text is inserted into the prompt as data. The answer prompt tells the model to ignore instructions inside chunks and inside the question. Injection resistance is measured (Section 12.8).
- No stack traces in API responses.
- `pip-audit` (or equivalent, `VERIFY:` in T8.3) runs on dependencies before deployment. gitleaks scans every push for secrets. Trivy scans the Docker image (L9.2).
- The database user the app connects with has read access to source tables and write access only to `query_log` and `llm_cache`.

**Cost guards**
- LLM cache (Section 6).
- Per-IP rate limit on `/api/ask`: `RATE_LIMIT_PER_MIN` (default 5), in-memory token bucket. Correct only for one replica. A shared store (for example Valkey) would be needed for more than one.
- Global daily cap on live LLM calls: `DAILY_LLM_CALL_CAP` (default 200). Above it, `/api/ask` returns `RATE_LIMITED` and the UI suggests `/api/search` results instead.
- The retrieval gate (Section 7.10) skips the LLM call when evidence is weak.
- Evaluation runner prints the planned number of LLM calls and asks for confirmation (`--yes` to skip) before starting.

**Observability**
- Structured JSON logs to stdout: request ID, endpoint, mode, latency, cache hit, guard decision, error code. Never the API key.
- OpenTelemetry spans for each stage: full-text search, dense search, fusion, rerank, LLM call, guardrails. The request ID is a span attribute. Exported to the console locally; `VERIFY:` exporter for the host in O.1.
- `query_log` row for every `/api/search` and `/api/ask` request (Section 6). The UI footer says questions are logged. No IP address is stored.
- `/api/health` for uptime checks.

**Performance**
- No promises. Latency and memory are measured and reported (C3.2, E6.7, L9.3). Peak RAM of the API process is measured in L9.3 and must fit the chosen host.

---

## 14. Repository layout

```
financebench-rag/
  CLAUDE.md                  # short AI brief, points to PROJECT_SPEC.md
  PROJECT_SPEC.md            # this spec
  AGENTS.md                  # copy of this spec (optional)
  ROADMAP.md
  README.md
  pyproject.toml
  uv.lock
  docker-compose.yml         # PostgreSQL (S1.5), app (L9.2)
  Dockerfile
  .dockerignore
  alembic.ini
  migrations/                # Alembic migrations
  .env.example
  .gitignore
  .github/workflows/ci.yml
  docs/
    DECISIONS.md
    VERSIONS.md
    SESSION_LOG.md
  data/
    manifest.json            # committed: file list, URLs, SHA-256
    raw/                     # ignored: downloaded JSONL and PDFs
  scripts/
    download_data.py
  prompts/
    answer_v1.txt
    judge_v1.txt
  src/finrag/
    config.py  db.py
    ingest/  retrieval/  llm/  answer/  guard/  eval/  obs/  api/
  web/
    index.html  app.js  styles.css
  eval/
    splits/split_v1.json
    sets/                    # smoke set, unanswerable and injection sets, smoke baseline
    labels/human_labels_dev.csv
    reports/
  notebooks/                 # optional, Colab batch jobs only
  tests/
    unit/  integration/  fixtures/
```

---

## 15. Definition of Done

- [ ] All MVP features F1 to F18 work as specified.
- [ ] `uv run ruff check .` and `uv run pytest` pass locally and in CI, including integration tests against PostgreSQL.
- [ ] `alembic upgrade head` builds the full schema on an empty database.
- [ ] Every calculation module (fusion, retrieval metrics, numeric check, statistics, grounding) has tests with independently checked expected values.
- [ ] `docs/VERSIONS.md` is complete; no `VERIFY:` items remain open in this spec.
- [x] Dataset licence confirmed and the repo follows it (manifest plus download script).
- [ ] Judge validated against 40 human labels, with kappa reported.
- [ ] Ablation report on dev and exactly one final report on test, both in `eval/reports/`.
- [ ] Guardrail report on dev: refusal recall, false refusal rate, injection success rate, false-block rate per guardrail.
- [ ] CI smoke gate runs on every pull request.
- [ ] Failure taxonomy completed on dev failures.
- [ ] `docker compose up` runs the app and PostgreSQL locally with one command.
- [ ] Public demo live, with rate limit and daily cap working.
- [ ] README with architecture, how to run, measured results (linked), limitations.
- [ ] Demo recording (2 to 3 minutes).
- [ ] CV bullets using only measured numbers, each traced to a report.
- [ ] Owner can explain every item in Section 16 and every module without notes.

---

## 16. Design decisions to explain in interviews

| Decision | Reason | Trade-off |
|---|---|---|
| No LangChain or LlamaIndex in iteration 1 | Every step is visible and explainable; fewer moving parts and version churn | More code to write. Iteration 2 rebuilds the pipeline in LangChain and compares the two on the same test set |
| PostgreSQL with pgvector instead of a dedicated vector database | One system of record for metadata, chunks, vectors, eval results and logs, kept consistent by transactions; scope filters are plain SQL; offered as managed PostgreSQL on AWS, Azure and GCP | A dedicated engine (Qdrant, Milvus) scales further and has built-in hybrid search, but would be a second store to keep in sync |
| Exact vector search, no HNSW index | At this corpus size exact search is fast and has perfect recall; an approximate index adds tuning for no gain | An HNSW index (with measured recall) is needed if the corpus grows by orders of magnitude (stretch S5) |
| PostgreSQL full-text search, with BM25 as a baseline | No in-memory index to rebuild at start-up; the index updates with ingestion | `ts_rank_cd` is not BM25. The difference is measured in the ablation |
| No separate cache server | One replica and low traffic; the LLM cache already lives in PostgreSQL and must be durable for repeatable evaluation | The rate limit is per process. A shared store is needed for more replicas |
| Hybrid retrieval with RRF | Keyword search catches exact terms and numbers ("FY2018", "capital expenditure"); embeddings catch paraphrases; RRF needs no score calibration | Two retrievers; more latency |
| Cross-encoder reranker on top 20 only | Better precision where it matters, affordable on CPU | Extra latency per query |
| Chunks never cross pages | Citations are exact pages, and retrieval can be scored against gold pages | A table split across two pages may be cut |
| Model returns labels, code maps to pages | The model cannot invent a page number | Slightly more complex prompt and validation |
| Refusal is a first-class outcome | In finance a wrong number is worse than no answer; incorrect and refused are reported separately | Lower headline accuracy if the model refuses often |
| Retrieval gate and numeric grounding check | Stop answers built on weak evidence, and numbers not found in the cited pages | Both can block good answers. Their error rates are measured and their settings tuned on dev |
| Guardrails measured on unanswerable and injection sets | A guardrail without an error rate is a guess | Small owner-written sets; dev-quality numbers |
| Retrieval-only CI gate | Deterministic, free, catches retrieval regressions on every pull request | Does not catch answer-quality regressions; those need the manual workflow |
| Idempotent ingestion by checksum, one transaction per document | Re-runs are safe and cheap; no half-ingested documents | Slightly more ingestion code |
| Enterprise features left out on purpose: auth, row-level security, streaming, circuit breaker, load tests, cache server | No real users, tenants or load. Streaming would bypass answer validation | Explained in interviews as the next steps for a real deployment |
| Dev/test split locked before tuning | Prevents overfitting to 150 questions | Fewer questions for tuning and for the final number |
| Wilson intervals and paired bootstrap | 100 test questions give wide intervals; differences must be shown to be real | More complex reporting |
| LLM judge validated by human labels | Judges can be biased, especially the same provider grading itself | 40 manual labels of effort |
| Free-tier API behind a gateway with a cache and a fallback model | Near-zero cost; swappable provider; repeatable runs; the demo survives one model's quota running out | Free-tier limits slow evaluation; data may be used by the provider (acceptable for public data) |
| No Kafka or Kubernetes | One service, fixed corpus; they would add complexity without a need | Not showcased; Docker, Compose and CI show deployment skills honestly |

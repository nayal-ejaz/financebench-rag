# VERSIONS.md

Filled in during task S1.2 (and S1.4, C3.2, C3.4, T8.3). Nothing in this file is guessed. Every row needs a source and the date it was checked.
Version changes later go through a Change Request (`/change`).

## Language and tools

| Item | Version | Licence | Source checked | Date checked |
|---|---|---|---|---|
| Python | Python 3.12.16 | PSF | | |
| uv | | | | |
| Git | | | | |
| Docker | | | | |


## Database (S1.5)

| Item | Version | Licence | Source checked | Date checked |
|---|---|---|---|---|
| Docker image | `pgvector/pgvector:0.8.7-pg18` (pinned tag, not the moving `pg18`) | PostgreSQL Licence | https://hub.docker.com/r/pgvector/pgvector/tags | 2026-12-12 |
| PostgreSQL | 18 | PostgreSQL Licence | same image tag | 2026-12-12 |
| pgvector | 0.8.7 (spec minimum 0.8.7: security fixes in 0.8.2 and 0.8.7) | PostgreSQL Licence | same image tag | 2026-12-12 |
| Volume mount path | `/var/lib/postgresql` (changed in PostgreSQL 18; the old `/var/lib/postgresql/data` mount does not persist data on 18+) | n/a | https://hub.docker.com/_/postgres (PGDATA section) | 2026-12-12 |

Not chosen: `1.0.0-pg18` and `1.0.0-pg19`. pgvector 1.0.0 is a major release published about 2026-12-08 (five days old when checked), the project only needs exact `<=>` search which 0.8.7 has, and hosted PostgreSQL support for 1.0.0 and PostgreSQL 19 is unconfirmed. Revisit in L9.1 when the host is chosen.

## Runtime libraries

| Library | Version | Licence | Source checked | Date checked |
|---|---|---|---|---|
| fastapi | | | | |
| uvicorn | | | | |
| pydantic | 2.14.2 | MIT | https://pypi.org/project/pydantic/ | 2026-11-03 |
| pydantic-settings | 2.16.2 | MIT | https://pypi.org/project/pydantic-settings/ | 2026-11-03 |
| sqlalchemy | 2.1.10 | MIT | uv.lock; package METADATA | 2026-12-12 |
| psycopg (with `[binary]` extra, psycopg-binary 3.3.10) | 3.3.10 | LGPL-3.0-only | uv.lock; package METADATA | 2026-12-12 |
| alembic | 1.20.1 | MIT | uv.lock; package METADATA | 2026-12-12 |
| pypdf | | | | |
| rank-bm25 | | | | |
| numpy | | | | |
| sentence-transformers | | | | |
| torch (CPU build) | | | | |
| google-genai (Gemini SDK, `VERIFY:` package name) | | | | |

## Development libraries

| Library | Version | Licence | Source checked | Date checked |
|---|---|---|---|---|
| pytest | 9.2.0 | MIT | https://pypi.org/project/pytest/ | 2026-11-03 |
| ruff | 0.17.3 | MIT | https://pypi.org/project/ruff/ | 2026-11-03 |
| statsmodels (reference values only) | | | | |
| pytest-cov | | | | |
| pip-audit (or alternative) | | | | |

## CI actions

| Action | Version | Licence | Source checked | Date checked |
|---|---|---|---|---|
| actions/checkout | v6 | MIT | https://github.com/actions/checkout/releases | 2026-11-03 |
| astral-sh/setup-uv | v8.1.0 | VERIFY | https://github.com/astral-sh/setup-uv/releases | 2026-11-03 |

## Models

| Use | Model ID | Licence | Size | Query prefix (if any) | Source | Date checked |
|---|---|---|---|---|---|---|
| Embeddings | | | | | | |
| Reranker | | | | n/a | | |
| Answer LLM | gemini-3.5-flash-lite | Provider terms | n/a | n/a | https://ai.google.dev/pricing (ID); AI Studio rate-limit page (availability) | 2026-11-03 |
| Judge LLM | gemini-3.1-flash-lite | Provider terms | n/a | n/a | https://ai.google.dev/pricing (ID); AI Studio rate-limit page (availability) | 2026-11-03 |

## Recorded defaults and limits

| Item | Value | Source | Date checked |
|---|---|---|---|
| rank-bm25 `BM25Okapi` default k1 | | | |
| rank-bm25 `BM25Okapi` default b | | | |
| Gemini answer model free tier (gemini-3.5-flash-lite): RPM / RPD / TPM | 15 / 500 / 250K | AI Studio rate-limit page, owner's project | 2026-11-03 |
| Gemini judge model free tier (gemini-3.1-flash-lite): RPM / RPD / TPM | 15 / 500 / 250K | AI Studio rate-limit page, owner's project | 2026-11-03 |
| Gemini paid price per 1M input / output tokens, gemini-3.5-flash-lite (text) | $0.30 / $2.50 | https://ai.google.dev/pricing | 2026-11-03 |
| Gemini paid price per 1M input / output tokens, gemini-3.1-flash-lite (text) | $0.25 / $1.50 | https://ai.google.dev/pricing | 2026-11-03 |

## Dataset

| Item | Value | Source | Date checked |
|---|---|---|---|
| FinanceBench repo commit used | | | |
| FinanceBench licence | | | |
| Number of questions | | | |
| Number of distinct documents | | | |
| Evidence page numbering (0- or 1-based) | | | |

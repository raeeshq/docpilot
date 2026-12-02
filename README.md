# DocPilot

**An AI application that reads invoices and receipts and approves or flags them.** Upload a document and get an approval decision in seconds, with a clear reason for every flag.

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Pydantic AI](https://img.shields.io/badge/Pydantic_AI-E92063?logo=pydantic&logoColor=white)
![React 19](https://img.shields.io/badge/React_19-149ECA?logo=react&logoColor=white)
![Azure](https://img.shields.io/badge/Azure-Container_Apps-0078D4?logo=microsoftazure&logoColor=white)

https://github.com/user-attachments/assets/4bb096df-c2be-49cd-90c3-0fd386997f06

## Overview

Expense review is still largely manual: someone reads each document, re-types its fields, and checks them against company policy. DocPilot automates that workflow. An LLM classifies the document and extracts its fields into a typed schema, then deterministic business rules either approve it or route it to human review with an explanation.

The project focuses on what makes an LLM feature production-ready: structured outputs, measured accuracy, end-to-end tracing, and a secure cloud deployment.

## How it works

```mermaid
flowchart LR
    A[Upload<br/>PDF · PNG · JPEG] --> B{Classify}
    B -->|invoice| C[Extract<br/>invoice fields]
    B -->|receipt| D[Extract<br/>receipt fields]
    B -->|other / unreadable| E[Explain why it<br/>can't be processed]
    C --> F[Validate<br/>against policy]
    D --> F
    F --> G[Approved<br/>or Needs review]
```

1. **Classify.** A fast model labels the upload as an invoice, a receipt, another document, or unreadable. Poor scans get a request for a clearer copy instead of a guess.
2. **Extract.** A stronger model extracts the key fields (vendor, dates, total, currency, category) into a strict Pydantic schema. Fields that are visible but illegible are marked as unreadable rather than invented.
3. **Validate.** Plain Python rules check the data against policy: approved vendors, due dates, approval limits, reimbursable categories, per-category spending caps, and a 90-day submission window. Any issue sends the document to human review.

## Highlights

- **The model reads; code decides.** Approval comes from deterministic, unit-tested rules, so every outcome is explainable and repeatable.
- **Explicit uncertainty.** "Unreadable" is part of the schema for both documents and individual fields, so gaps are reported, not filled with guesses.
- **Measured accuracy.** Golden-set evals run the real models on a small, hand-labelled set of documents and compare every field. All 18 cases pass. [→ Evals](#evals)
- **End-to-end tracing.** Each document produces one Langfuse trace with the original file, every model call, and the validation result. [→ Observability](#observability)
- **Secure by default.** Azure Container Apps pulls its image and secrets through a managed identity and Key Vault, with no credentials in code or configuration. [→ Deployment](docs/deployment.md)
- **Layered, testable design.** API → service → pipeline → database, with dependency injection throughout. 63 unit and API tests run offline with no API keys. [→ Architecture](docs/architecture.md)

## Evals

Golden-set evals run the real models on labelled sample documents and check every output against the expected answer. The set is small and hand-labelled, so it works as a regression check when prompts or models change, not as a measure of accuracy at scale.

| Eval | Cases | Covers | Result |
|---|---|---|---|
| Classification | 8 | Invoices, receipts, other documents, unreadable scans | 8 / 8 |
| Invoice extraction | 5 | All invoice fields, including missing and illegible ones | 5 / 5 |
| Receipt extraction | 5 | All receipt fields, including the expense category | 5 / 5 |

Extraction is scored strictly: a case passes only if **every field** matches exactly, including which fields are marked unreadable. Dates and amounts are compared as typed values, not strings.

Each eval is a pytest suite in `backend/evals/` with a `golden.json` and its sample files. Run `uv run pytest evals -v` from `backend/` (needs an OpenAI key). Each failure lists the fields that differ.

## Observability

Each processed document produces one [Langfuse](https://langfuse.com/) trace:

```
process-document          the uploaded file, attached once
├── classify-document     model call: prompt, output, tokens, latency
├── extract-invoice       (or extract-receipt) model call
└── validate-document     decision and issues
```

- **Tracing.** Pydantic AI agents send OpenTelemetry spans to Langfuse. The file is attached to the root span only, not copied into every model span. Each trace records the environment and the detected document type.
- **Logs.** Application logs go to stdout, which Azure collects into Log Analytics.
- **Health checks.** Liveness and readiness endpoints for the container platform. [→ Deployment](docs/deployment.md#health-checks)

## Tech stack

| Layer | Tools |
|---|---|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS v4, shadcn/ui |
| **Backend** | Python 3.12, FastAPI, Pydantic AI, SQLAlchemy 2, Alembic |
| **AI** | OpenAI: `gpt-5.4-mini` (classification), `gpt-6.1-terra` (extraction) |
| **Data & auth** | Supabase (Postgres and Auth) |
| **Observability** | Langfuse (OpenTelemetry), Azure Log Analytics |
| **Infrastructure** | Docker, Azure Container Apps, Container Registry, Key Vault, Static Web Apps |
| **Tooling** | uv, pnpm, pytest, Ruff, ESLint, Prettier |

## Running locally

Requires Python 3.12 with [uv](https://docs.astral.sh/uv/), Node.js with [pnpm](https://pnpm.io/), and Supabase, OpenAI, and Langfuse keys in `backend/.env` and `frontend/.env.local` (see the `.env.example` files).

```bash
cd backend && uv sync && uv run alembic upgrade head && uv run python -m scripts.seed_vendors
uv run fastapi dev app/main.py           # API on http://localhost:8000
```

```bash
cd frontend && pnpm install && pnpm dev  # app on http://localhost:5173
```

Sample documents are in `backend/evals/*/samples/`. Run `uv run pytest` for the offline test suite and `uv run pytest evals` for the model evals.

## Limitations and next steps

- **Small eval set.** 18 labelled documents catch regressions but don't measure accuracy across many layouts. Next: a larger, more varied set with per-field accuracy scores.
- **Fixed currency rates.** Rates are hard-coded so validation stays deterministic. Next: a daily rate source, stored so past decisions can be reproduced.
- **USD-only invoice limit.** Invoices in any other currency always go to review. Next: limits per currency, or conversion to USD as receipts already use.
- **No document history.** Uploads are processed in memory and never stored. Next: store results so reviewers can see and resolve flagged documents.
- **No CI pipeline.** Tests, linting and releases run by hand. Next: GitHub Actions for tests and lint on every push, and automated deploys.

## Documentation

- [Architecture](docs/architecture.md): system design, request flow, validation rules and design decisions
- [Deployment](docs/deployment.md): Azure infrastructure, security, configuration and releases

## License

[MIT](LICENSE) © 2026 Raees 

# Architecture

How DocPilot is built, how a request flows through it, and why it is designed this way.

## System overview

```mermaid
flowchart LR
    U[Browser<br/>React SPA] -->|sign in| S[Supabase Auth]
    U -->|POST /documents<br/>Bearer token| A[FastAPI backend]
    A -->|verify token| S
    A -->|classify, extract| O[OpenAI]
    A -->|approved vendors| P[(Supabase Postgres)]
    A -->|traces| L[Langfuse]
```

- **Frontend** (`frontend/`): React single-page app. Signs users in with Supabase and uploads documents to the API.
- **Backend** (`backend/`): FastAPI service that runs the document pipeline and returns a decision. It is stateless: uploads are processed in memory and never stored.
- **Supabase**: user authentication, plus the Postgres database that holds the approved vendor list.
- **OpenAI**: two models, a fast one for classification and a stronger one for extraction.
- **Langfuse**: one trace per processed document.

## Backend layers

Each layer depends only on the layer below it. Dependencies are injected, so every layer can be tested with fakes.

| Layer | Path | Responsibility |
|---|---|---|
| API | `app/api/` | Routes, auth, upload checks, response schemas |
| Service | `app/services/documents.py` | Runs the pipeline stages in order |
| Pipeline | `app/pipeline/` | Classification, extraction, validation |
| Database | `app/database/` | SQLAlchemy models and repositories |
| Core | `app/core/` | Settings and observability setup |

The LLM agents are built once at startup (`app/main.py`) and shared across requests. A database session is opened per request.

## Request lifecycle

1. **Authenticate.** The frontend sends the user's Supabase access token. The API verifies it against Supabase's public keys (cached) and returns `401` if it is invalid or expired.
2. **Check the upload.** Only PDF, PNG and JPEG files up to 10 MB are accepted (`415` / `413` otherwise).
3. **Classify.** The classifier labels the document `invoice`, `receipt`, `other` or `unreadable`. For the last two, the pipeline stops and returns a message to the user.
4. **Extract.** The invoice or receipt extractor returns a typed Pydantic model.
5. **Validate.** Rules check the extracted fields and return `approved` or `needs_review` with a list of issues.

The response contains the document type, the extracted fields, the validation result, and an optional message.

## Pipeline

### Classification and extraction

Both stages are [Pydantic AI](https://ai.pydantic.dev/) agents with a structured `output_type`, so the model's response is validated against the schema and retried on failure. Prompts are kept as Markdown files next to the code (`prompt.md`).

| Schema | Fields |
|---|---|
| `ExtractedInvoice` | vendor name, invoice number, invoice date, due date, total, currency |
| `ExtractedReceipt` | merchant name, receipt date, total, currency, expense category |

Every field is optional. A field that is visible but illegible is listed in `unreadable_fields` instead of being guessed, so validation can tell "missing" from "unreadable".

### Validation rules

Rules are plain functions in `app/pipeline/validation/rules/`. Each returns a list of issues, and any issue means `needs_review`. Limits are set in `ValidationPolicy` (`app/pipeline/validation/policy.py`).

| Applies to | Rule | Flags when |
|---|---|---|
| Both | Empty fields | A field is missing or unreadable |
| Invoice | Known vendor | The vendor is not on the approved list |
| Invoice | Due date | The due date is before the invoice date, or has passed |
| Invoice | Approval limit | The total is above the limit for its currency (USD 5,000), or no limit is set for that currency |
| Receipt | Category | The category is not reimbursable |
| Receipt | Category limit | The total, converted to USD, is above the category cap |
| Receipt | Submission window | The receipt is dated in the future or more than 90 days ago |

Category caps (USD): travel 1,500 · training 1,000 · lodging 500 · office supplies 250 · meals 100.

Currency conversion uses a fixed rate table (`currency.py`) so results are deterministic.

### Vendor matching

Approved vendors are stored with a normalized name, so variants of the same name match: `"The ACME, Inc."`, `"Acme LLC"` and `"acme"` all become `acme`. Normalization removes accents, punctuation, a leading "the", and trailing legal suffixes such as Inc, Ltd or GmbH.

## Data model

One table, `vendors` (`id`, `name`, `normalized_name` unique, `created_at`), managed with Alembic migrations. Seed it with `uv run python -m scripts.seed_vendors`.

## Design decisions

- **The model reads; code decides.** LLMs only classify and extract. An approval made by a model could change between runs and couldn't be audited. Rules give the same answer every time, each flag says why it was raised, and a policy change is a code change with tests rather than a prompt edit.
- **Two models.** Classification is simple and runs on every upload, so it uses a small, fast model. Extraction needs accuracy, so it uses a stronger one. Both can be changed through configuration.
- **Uncertainty is part of the schema.** `unreadable` exists both as a document type and per field, so the model has an honest option other than guessing.
- **Classify before extracting.** Rejecting non-expense documents and poor scans early avoids spending an extraction call and producing misleading output.
- **Stateless processing.** Uploads are never stored, which keeps the backend simple and limits the sensitive data it holds.
- **Fixed currency rates.** These keep validation deterministic and testable. A live rate source could replace them.

## Testing

| Suite | Command (from `backend/`) | Needs API keys |
|---|---|---|
| Unit and API tests | `uv run pytest` | No |
| Model evals | `uv run pytest evals` | Yes |

Unit tests cover rules, currency conversion, vendor normalization, the validator and the service. API tests use FastAPI's test client with fake dependencies.

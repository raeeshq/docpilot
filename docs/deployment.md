# Deployment

DocPilot runs on Azure: the backend as a container on Azure Container Apps, the frontend on Azure Static Web Apps.

## Infrastructure

```mermaid
flowchart LR
    U[Browser] --> SWA[Static Web Apps<br/>frontend]
    U -->|HTTPS| ACA[Container Apps<br/>backend]
    ACA -->|pull image| ACR[Container Registry]
    ACA -->|read secrets| KV[Key Vault]
    ACA -->|logs| LA[Log Analytics]
    ACA --> EXT[Supabase · OpenAI · Langfuse]
```

| Resource | Purpose |
|---|---|
| Container Apps | Runs the backend container |
| Container Registry | Stores backend images |
| Key Vault | Stores API keys and the database URL |
| Managed identity | Lets the container app pull images and read secrets |
| Log Analytics | Collects container logs |
| Static Web Apps | Hosts the built frontend |

All resources were created manually with the Azure CLI (`az`). The repository contains no infrastructure-as-code.

## Security

- **No stored credentials.** The container app uses a managed identity, with `AcrPull` on the registry and `Key Vault Secrets User` on the vault. No registry passwords or secrets are kept in code, images or configuration.
- **Secrets come from Key Vault** as Key Vault references, and reach the app as environment variables at runtime. `.dockerignore` keeps `.env` files out of the image.
- **Non-root container.** The image runs as an unprivileged `app` user, and the runtime stage has no build tools.
- **Authenticated API.** Every `/documents` request needs a valid Supabase token.
- **Locked-down CORS.** Only the frontend's origin is allowed, and only `GET` and `POST`.
- **No public API docs.** `/docs` and `/openapi.json` are served only when `ENVIRONMENT=development`.

## Configuration

Backend settings are environment variables (see [`backend/.env.example`](../backend/.env.example)).

| Variable | Source in production |
|---|---|
| `DATABASE_URL`, `OPENAI_API_KEY`, `LANGFUSE_SECRET_KEY` | Key Vault secret |
| `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` | Plain setting (public values) |
| `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_BASE_URL` | Plain setting |
| `CORS_ORIGINS` | Plain setting, e.g. `["https://<frontend-domain>"]` |
| `ENVIRONMENT` | Not set (defaults to `production`) |

The frontend needs `VITE_API_URL`, `VITE_SUPABASE_URL` and `VITE_SUPABASE_PUBLISHABLE_KEY` at **build time**, because Vite inlines them into the bundle.

## Releasing

### Backend

```bash
cd backend

# 1. Apply any new database migrations
uv run alembic upgrade head

# 2. Build the image in the registry
az acr build --registry <registry> --image docpilot-api:<version> .

# 3. Roll out the new image
az containerapp update --name <app> --resource-group <group> \
  --image <registry>.azurecr.io/docpilot-api:<version>
```

Container Apps creates a new revision and moves traffic to it once it is running.

### Frontend

```bash
cd frontend && pnpm build   # outputs dist/
```

Deploy `dist/` to Static Web Apps, for example with the [SWA CLI](https://azure.github.io/static-web-apps-cli/) (`swa deploy ./dist --env production`).

## Health checks

| Endpoint | Checks | Use as |
|---|---|---|
| `GET /health` | The process is running | Liveness probe |
| `GET /health/ready` | The database is reachable (`503` if not) | Readiness probe |

# HireFlow backend configuration

## Local development

Keep the existing `backend/.env`. For a new checkout, copy
`backend/.env.example` to `backend/.env` and supply a Gemini key if needed.
The backend loads this file relative to its source location, independent
of the shell's current directory. Process environment variables take precedence.

From the repository root, run `docker compose up -d` for local dependencies.
The root `.env.example` documents optional Compose overrides; copy it to
root `.env` only if needed. It is separate from the backend settings file.
Defaults retain the existing database/user/password and persistent volumes.
Published ports bind to localhost. Set SERVICE_BIND_HOST explicitly if
remote access is needed. This Compose file is for local development.

From `backend/`, run:
`uv run uvicorn app.main:app --reload`

APP_ENV defaults to development; supported values are development, test,
and production. DEBUG defaults to false. Set DEBUG=true locally to enable
FastAPI debug responses and SQL query logging. Do not share those logs:
SQL parameters can contain user data.

## Production configuration

Set APP_ENV=production in the process/container environment, not just in
a local dotenv file. In this mode the backend ignores the development
.env file and requires configuration from the environment or explicitly
configured Pydantic secret files.

Supply APP_NAME, DATABASE_URL, REDIS_URL, QDRANT_URL, and JWT_SECRET.
Use a PostgreSQL SQLAlchemy URL with the psycopg driver
(`postgresql+psycopg://...`); URL-encode special characters in credentials.
Use deployment-specific service URLs and credentials, not local examples.
Supply GEMINI_API_KEY for Gemini-powered features.

DEBUG must be false. JWT_SECRET must contain at least 32 characters;
generate a cryptographically random value with
`python -c 'import secrets; print(secrets.token_urlsafe(48))'`
and store it in the deployment's secret manager. Length validation does
not establish randomness. Never commit the generated value.

JWT_ALGORITHM defaults to HS256; ACCESS_TOKEN_EXPIRE_MINUTES defaults to
30 and must be positive. GEMINI_MODEL defaults to gemini-2.5-flash.
The existing QDRANT_URL Python accessor uses the same QDRANT_URL environment
setting as qdrant_url.

From `backend/`, with production variables supplied, the startup command is:
`uv run uvicorn app.main:app --host 0.0.0.0 --port 8000`

Missing required values, invalid APP_ENV, production DEBUG=true, or a short
production JWT secret fail configuration validation at startup.

### Production Docker

The repository root contains `docker-compose.prod.yml`, separate from the
local dependency-only Compose file. Copy `.env.production.example` to
`.env.production`, replace every placeholder, and keep the real file out of
Git. The supplied example configures the public frontend origin as
`https://hireflow.aquaries.dev` and the accepted API host as
`api.hireflow.aquaries.dev`.

Build the image, apply database migrations as a one-off job, and then start
the production stack from the repository root:

`docker compose --env-file .env.production -f docker-compose.prod.yml build backend`

`docker compose --env-file .env.production -f docker-compose.prod.yml run --rm migrate`

`docker compose --env-file .env.production -f docker-compose.prod.yml up -d`

The backend runs as UID/GID 10001 without reload, drops Linux capabilities,
and binds its published port to `127.0.0.1` by default for a host reverse
proxy. PostgreSQL, Redis, and Qdrant are reachable only on an internal Docker
network. Set `FORWARDED_ALLOW_IPS` to the exact proxy IP or CIDR that connects
to Uvicorn; never use `*` in production.

The image installs Tesseract for image OCR and includes a pinned, 8-bit ONNX
export of `all-MiniLM-L6-v2`. The build verifies a sample embedding and requires
registry and Hugging Face access. The API starts before loading the model and
shares one model per worker for matching and the coach. Uploaded resumes and job
descriptions persist in the `backend_storage` volume; PostgreSQL and Qdrant
use their own persistent volumes. Redis stores rate-limit counters only and
is intentionally ephemeral.

The image health check uses `/health`. Use `/ready` from the reverse proxy or
deployment platform when traffic should be gated on PostgreSQL, Redis, and
Qdrant. Inspect status with:

`docker compose --env-file .env.production -f docker-compose.prod.yml ps`

Do not start the API until the migration job succeeds. In an orchestrator,
run the same `alembic upgrade head` command as a single release job before
rolling out API replicas.

## Security configuration

`FRONTEND_ORIGINS` and `TRUSTED_HOSTS` are JSON arrays. CORS allows only
the listed origins, methods, and headers; browser credentials are disabled
because authentication uses bearer tokens. Trusted hosts reject unexpected
Host headers. Production requires deployment-specific values instead of the
local defaults.

Login and registration share Redis-backed limits by hashed client IP and
hashed normalized email. The default is 10 attempts per 60 seconds.
Rate limiting defaults off in development and on in production; production
refuses an explicit disabled setting. Redis failure fails open during local
development and returns 503 in production so authentication cannot silently
bypass its limit. Keys do not contain raw IP or email values.

When the API is behind a reverse proxy, configure the server to trust forwarded
client addresses only from that proxy. Otherwise every request may appear to
come from the proxy, making the per-IP limit inaccurate.

## Logging and error responses

`LOG_LEVEL` accepts DEBUG, INFO, WARNING, ERROR, or CRITICAL and defaults to
INFO. Production rejects DEBUG. HireFlow application logs are JSON records
written to stdout. Request records include a request ID, method, URL path,
status, and duration. They intentionally omit query strings, request and
response bodies, cookies, authorization headers, and configured secrets.
Existing `app.*` background-task loggers use the same JSON formatter.

Clients may send `X-Request-ID` using 1-64 letters, digits, dots, underscores,
or hyphens. Invalid values are replaced. Responses that reach the application
include the request ID in the response header; application error responses also
include it in the JSON body:

`{"detail": "...", "request_id": "..."}`

Expected HTTP errors preserve their existing status, detail, and headers.
Validation errors contain only type, location, and message; rejected input
values and validation context are omitted. Unexpected production errors return
a generic 500 response, and production request logs record the exception type
without its message or traceback. With `DEBUG=true` in local development,
FastAPI keeps its detailed traceback response and the application logger
includes exception information.

## Health and readiness

`GET /health` is the liveness endpoint. It returns
`{"status": "healthy"}` when the API process can serve requests and does not
contact external services.

`GET /ready` is the readiness endpoint. It runs bounded checks concurrently:
`SELECT 1` for PostgreSQL, `PING` for Redis, and the collections endpoint for
Qdrant. It returns HTTP 200 with `status: ready` only when all three succeed.
Any failure returns HTTP 503 with `status: not_ready`. Responses list only each
dependency as `ready` or `unavailable`, use `Cache-Control: no-store`, and never
include connection URLs, credentials, exception messages, or internal client
configuration. Gemini is not a readiness dependency because the API can start
and serve non-AI operations without making a model request.

`HEALTH_CHECK_TIMEOUT_SECONDS` defaults to 2 and accepts values from 1 through
10. Configure an orchestrator or load balancer to use `/health` for liveness
and `/ready` for readiness.

## Credential hygiene and scope

Local .env files are ignored. The previously tracked backend/.env remains
on the developer's machine but is removed from future Git snapshots.
Old commits still contain its credentials: rotate the JWT secret, Gemini
key, and any reused credentials before deployment. JWT rotation invalidates
existing tokens. This change does not rewrite Git history.

Phase 17.1 covers environment configuration only. Security middleware,
logging/error handling, readiness probes, production Docker packaging,
and full production verification remain for subsequent sub-phases.

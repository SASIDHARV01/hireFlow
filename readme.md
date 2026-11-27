# HireFlow

HireFlow helps job seekers compare a resume with a target role, see which skills they can demonstrate, and turn the gaps into a learning plan. Each account has its own workspace for resumes, saved roles, analyses, roadmaps, and conversations.

## What you can do

| Feature | What it supports |
| --- | --- |
| Workspace | Register, sign in, and set your career goals and daily learning time. |
| Resume versions | Upload PDF or DOCX resumes, choose an active version, review suggestions, and compare versions side by side. Generated versions are stored as plain text. |
| Target roles | Add a job description as text, a PDF, an image, or a public HTML page. Image extraction uses Tesseract OCR. |
| Match analysis | Compare recognized skills and document similarity. The match score combines skill overlap (60%) and semantic similarity (40%). Use it as a preparation estimate. |
| Learning roadmap | Generate steps from the highest-priority skill gaps and track progress as you complete them. |
| AI career coach | Ask follow-up questions about your resume, analysis, and roadmap. The coach retrieves relevant excerpts from your workspace and sends them and recent chat messages to the configured Gemini provider. |

## Architecture

The browser talks to Next.js. Its server-side API routes forward authenticated requests to FastAPI. FastAPI stores account and workspace records in PostgreSQL and uploaded files on disk. Redis supports authentication rate limiting, and Qdrant stores searchable excerpts for the coach. Sentence Transformers generates embeddings locally on the backend.

| Path | Contents |
| --- | --- |
| [`frontend/`](frontend/) | Next.js App Router, React, TypeScript, Tailwind, and same-origin API routes. |
| [`backend/`](backend/) | FastAPI feature modules, SQLAlchemy models, Alembic migrations, and Python tests. |
| [`docker-compose.yml`](docker-compose.yml) | Local PostgreSQL, Redis, and Qdrant. |
| [`docker-compose.prod.yml`](docker-compose.prod.yml) | Production backend, dependencies, persistent volumes, and a one-off migration job. |

## Run locally

You need Docker with Compose v2, Node.js 22.18 or later, npm, and `uv` to manage Python 3.14. Install Tesseract on the host if you want image OCR while running the backend outside Docker. Initial setup needs access to package registries and Hugging Face for the embedding model.

### 1. Configure and start the dependencies

Run these commands from the repository root. They preserve existing environment files.

```sh
test -f backend/.env || cp backend/.env.example backend/.env
test -f frontend/.env.local || cp frontend/.env.example frontend/.env.local
docker compose up -d
docker compose ps
```

The default local ports are `5432` for PostgreSQL, `6379` for Redis, and `6333` for Qdrant. If you change them in the root Compose environment, update the matching connection URLs in `backend/.env`. Set `GEMINI_API_KEY` in `backend/.env` to try the AI coach.

### 2. Start the backend

In a terminal at the repository root, run:

```sh
cd backend
uv sync --frozen
uv run alembic upgrade head
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

If the migration cannot connect to PostgreSQL on first startup, wait for the database to accept connections and rerun the migration before starting FastAPI.

### 3. Start the frontend

In a second terminal at the repository root, run:

```sh
cd frontend
npm ci
npm run dev -- --hostname 127.0.0.1 --port 3000
```

Open [HireFlow](http://127.0.0.1:3000). The API exposes [Swagger UI](http://127.0.0.1:8000/docs), [process health](http://127.0.0.1:8000/health), and [dependency readiness](http://127.0.0.1:8000/ready). `/ready` checks PostgreSQL, Redis, and Qdrant. Test the coach separately if Gemini is configured.

## Verify the workflow

1. Register, sign in, and finish onboarding with a test account.
2. Upload a sample resume and save a job description with at least one skill the resume omits.
3. Run an analysis and inspect the matched skills, gaps, and score breakdown.
4. Generate a roadmap, complete a step, and reload to verify progress persists.
5. With Gemini configured, ask the coach which gap to tackle first and check its source excerpts against the workspace.

Run the automated checks from the repository root:

```sh
(cd backend && PYTHONDONTWRITEBYTECODE=1 uv run --frozen python -m unittest discover -s tests -v)
(cd frontend && npm run lint && npm run typecheck && npm test && npm run build)
```

The component guides describe additional live integration checks. [Backend guide](backend/README.md) · [Frontend guide](frontend/README.md)

## Deploy to production

### Render

Create the Render services in the same region so they can use Render's private network. Use a dedicated Supabase project for HireFlow's production PostgreSQL database. Keep local `.env` files out of the deployment.

| Component | Render configuration |
| --- | --- |
| PostgreSQL | Supabase Postgres. Select **Connect → Session pooler** in the Supabase dashboard. Copy the connection string, use its exact username and host on port `5432`, and change the scheme to `postgresql+psycopg://`. Add `sslmode=require` to the connection options and store it as the Render backend's `DATABASE_URL`. |
| Redis | Render Key Value. Use the internal URL for `REDIS_URL`. Redis holds rate-limit counters. |
| Qdrant | Docker private service using the Qdrant image pinned in `docker-compose.prod.yml`. Attach persistent storage at `/qdrant/storage`. Set `QDRANT_URL` to its internal HTTP address on port `6333`. |
| FastAPI | Docker private service from `backend/Dockerfile` with `backend/` as the root and build context. It listens on port `8000`. Set the pre-deploy command to `alembic upgrade head`, attach a persistent disk at `/app/storage`, and verify that the app can write to it. Start with `WEB_CONCURRENCY=1` and check memory usage with the embedding model loaded. |
| Next.js | Node web service rooted at `frontend/`. Build with `npm ci && npm run build` and start with `npm run start -- --hostname 0.0.0.0 --port "$PORT"`. Set `API_BACKEND_URL` to the FastAPI service's internal HTTP URL, including port `8000`. |

For a demo, Qdrant Cloud's Free Cluster can replace the Render Qdrant service. Set the cluster's HTTPS endpoint as `QDRANT_URL` and its database API key as `QDRANT_API_KEY` on the Render backend. Keep the key in Render's environment settings. [Qdrant Cloud setup](https://qdrant.tech/documentation/cloud/quickstart-cloud/)

Configure the API with `APP_ENV=production`, `APP_NAME`, `DEBUG=false`, a fresh `JWT_SECRET`, and the internal service URLs. Set `TRUSTED_HOSTS` to include the FastAPI service's internal hostname and `FRONTEND_ORIGINS` to include the public frontend origin. Set `APP_ORIGIN` on the frontend to its exact public HTTPS origin, without a trailing slash. Supply `GEMINI_API_KEY` on the backend only if you want to enable the coach.

Enter the URL-encoded Supabase database password in the connection string. Keep `DATABASE_URL` on the backend. HireFlow uses its existing SQLAlchemy models and authentication, and `alembic upgrade head` creates the tables in the new database. In the dedicated Supabase project, disable the Data API if no other integration uses it. [Supabase Postgres connections](https://supabase.com/docs/guides/database/connecting-to-postgres)

Smoke-test the frontend on its Render URL before attaching a domain. In the frontend service's **Settings → Custom Domains**, add the chosen hostname. Create the DNS record Render shows, verify the domain in Render, and wait for HTTPS. Update `APP_ORIGIN` and `FRONTEND_ORIGINS` for the custom hostname, then repeat the sign-in and workspace checks there. [Render custom domains](https://render.com/docs/custom-domains)

### Self-hosted Docker

The current Compose file deploys the API and its data services on a Docker host. Deploy the frontend as a separate Next.js server, either on the same host or on a Next.js-capable platform. The frontend server must be able to reach the API.

### 1. Configure production settings

From the repository root on the deployment host, create the environment file:

```sh
test -f .env.production || cp .env.production.example .env.production
```

Replace the sample database password and JWT secret. Keep `POSTGRES_PASSWORD` and the password in `DATABASE_URL` in sync, URL-encoding the password in the URL if needed. Set `FRONTEND_ORIGINS` to the exact HTTPS frontend origin and `TRUSTED_HOSTS` to the hostnames sent to FastAPI by your proxy or frontend. Set `FORWARDED_ALLOW_IPS` to the trusted proxy IP or CIDR. Add a production Gemini key if the coach will be enabled. Store real settings outside Git.

### 2. Build, migrate, and start the API

```sh
docker compose --env-file .env.production -f docker-compose.prod.yml config --quiet
docker compose --env-file .env.production -f docker-compose.prod.yml build backend
docker compose --env-file .env.production -f docker-compose.prod.yml run --rm migrate
docker compose --env-file .env.production -f docker-compose.prod.yml up -d
docker compose --env-file .env.production -f docker-compose.prod.yml ps
```

Proceed to startup after migration succeeds. The API binds to `127.0.0.1:8000` by default. Put a TLS reverse proxy in front if your frontend runs on a separate host or the API needs a public domain. Keep the data services internal. Back up the PostgreSQL, Qdrant, and upload volumes before infrastructure changes.

### 3. Build and start the frontend

Set these variables on the frontend host before building. Replace both example URLs with your actual deployment URLs.

```sh
cd frontend
export API_BACKEND_URL=https://api.hireflow.example.com
export APP_ORIGIN=https://hireflow.example.com
export NEXT_PUBLIC_API_BASE_URL=/backend
npm ci
npm run build
npm run start
```

Serve the frontend over HTTPS. Use `APP_ORIGIN` without a trailing slash so registration, login, and other mutations pass origin checks. On a managed Next.js platform, use `frontend` as the project root and configure the same environment variables there.

### 4. Check the deployment

- Verify that `/health` and `/ready` return HTTP 200 through the configured API endpoint.
- Run the workflow above on the deployed frontend with a test account and sample documents.
- Check that reloading preserves the session and roadmap progress, and verify Gemini separately if enabled.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Backend reports a missing setting | Check `backend/.env` locally or the production process environment. |
| A local analysis cannot load the embedding model | Make Hugging Face reachable for the first analysis or use a populated model cache. The production Docker build downloads and verifies the model ahead of time. |
| `/ready` returns 503 | Check that PostgreSQL, Redis, and Qdrant are running and that their URLs are reachable from the backend. |
| Frontend requests fail with 403 | Check that `APP_ORIGIN` matches the exact frontend URL and that the API hostname is in `TRUSTED_HOSTS`. |
| Image extraction fails locally | Run `tesseract --version` on the machine running FastAPI and verify that the image text is readable. |
| The coach is unavailable | Check the Gemini key and model setting, Qdrant connectivity, and whether the workspace has indexed content. |

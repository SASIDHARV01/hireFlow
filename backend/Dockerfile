# syntax=docker/dockerfile:1.7

ARG PYTHON_IMAGE=python:3.14-slim-bookworm@sha256:48b13b003dda20b16f9442b8475aa05fe21bf6579a8c881db92ffb4d8fd20f83
ARG UV_IMAGE=ghcr.io/astral-sh/uv:0.12.5@sha256:e85be844203885286c60ffad8a858d48afb6c5a5c237ca0e67f12e74b8f174b1

FROM ${UV_IMAGE} AS uv

FROM ${PYTHON_IMAGE} AS builder

COPY --from=uv /uv /uvx /bin/

ENV HF_HOME=/opt/huggingface \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/app/.venv

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
RUN uv pip install --python .venv/bin/python onnxruntime==1.26.0
RUN .venv/bin/python - <<'PY'
from pathlib import Path
from platform import machine

from huggingface_hub import hf_hub_download

model_dir = Path("/opt/minilm")
model_file = {
    "aarch64": "model_qint8_arm64.onnx",
    "x86_64": "model_quint8_avx2.onnx",
}[machine()]
model_options = {
    "repo_id": "sentence-transformers/all-MiniLM-L6-v2",
    "revision": "855bcf54d21334332f75db10bdd48970ff0ef547",
    "local_dir": model_dir,
}
hf_hub_download(filename="tokenizer.json", **model_options)
downloaded = hf_hub_download(filename=f"onnx/{model_file}", **model_options)
Path(downloaded).rename(model_dir / "model.onnx")
PY
COPY app/features/ai_coach/embeddings.py ./embedding_check.py
RUN MINILM_ONNX_MODEL_DIR=/opt/minilm .venv/bin/python - <<'PY'
from math import isclose
from runpy import run_path

generate_embedding = run_path("embedding_check.py")["generate_embedding"]
embedding = generate_embedding("HireFlow embedding build check")
assert len(embedding) == 384
assert isclose(sum(value * value for value in embedding), 1.0, rel_tol=1e-5)
PY

FROM ${PYTHON_IMAGE} AS runtime

ENV FORWARDED_ALLOW_IPS=127.0.0.1 \
    HF_HOME=/opt/huggingface \
    HF_HUB_DISABLE_TELEMETRY=1 \
    HF_HUB_OFFLINE=1 \
    MINILM_ONNX_MODEL_DIR=/opt/minilm \
    PATH=/app/.venv/bin:${PATH} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TRANSFORMERS_OFFLINE=1 \
    WEB_CONCURRENCY=2

RUN apt-get update \
    && apt-get install --no-install-recommends --yes \
        libgomp1 \
        tesseract-ocr \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 hireflow \
    && useradd \
        --create-home \
        --gid 10001 \
        --home-dir /home/hireflow \
        --shell /usr/sbin/nologin \
        --uid 10001 \
        hireflow

WORKDIR /app

COPY --from=builder --chown=hireflow:hireflow /app/.venv /app/.venv
COPY --from=builder --chown=hireflow:hireflow /opt/minilm/model.onnx /opt/minilm/tokenizer.json /opt/minilm/
COPY --chown=hireflow:hireflow app ./app
COPY --chown=hireflow:hireflow alembic.ini ./
COPY --chown=hireflow:hireflow migrations ./migrations

RUN mkdir -p storage/resumes storage/job_descriptions \
    && chown -R hireflow:hireflow storage

USER hireflow

EXPOSE 8000
STOPSIGNAL SIGTERM

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD ["python", "-c", "from json import loads; from os import environ; from urllib.request import Request, urlopen; host = loads(environ['TRUSTED_HOSTS'])[0].removeprefix('*.'); request = Request('http://127.0.0.1:8000/health', headers={'Host': host}); response = urlopen(request, timeout=3); raise SystemExit(0 if response.status == 200 else 1)"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--no-access-log", "--no-server-header", "--timeout-graceful-shutdown", "30"]

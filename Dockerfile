FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/app/.cache/huggingface \
    SENTENCE_TRANSFORMERS_HOME=/app/.cache/sentence_transformers

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements-embeddings.txt pyproject.toml README.md ./
COPY src ./src
COPY scripts ./scripts
COPY data ./data
COPY docs ./docs

RUN python -m pip install --upgrade pip setuptools wheel \
    && python -m pip install torch \
    && python -m pip install -r requirements.txt \
    && python -m pip install -r requirements-embeddings.txt \
    && python -m pip install -e .

RUN mkdir -p /app/data/raw /app/data/processed /app/.cache/huggingface /app/.cache/sentence_transformers

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health').read()"

CMD ["uvicorn", "semantic_docs.api.app:app", "--host", "0.0.0.0", "--port", "8000"]

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
COPY sample_dataset.yaml ./sample_dataset.yaml

RUN pip install --no-cache-dir .[api]

EXPOSE 8000

CMD ["uvicorn", "llm_eval_bench.app:app", "--host", "0.0.0.0", "--port", "8000"]

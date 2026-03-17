from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, File, UploadFile

from llm_eval_bench.engine import BenchmarkEngine
from llm_eval_bench.io import load_dataset

app = FastAPI(title="llm-eval-bench", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/evaluate")
async def evaluate(dataset: UploadFile = File(...)) -> dict[str, object]:
    content = await dataset.read()
    with NamedTemporaryFile(delete=False, suffix=".yaml") as temp_file:
        temp_file.write(content)
        temp_path = Path(temp_file.name)

    benchmark = BenchmarkEngine().run(load_dataset(temp_path))
    return benchmark.model_dump()

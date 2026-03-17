# Architecture Notes

## Core workflow

1. Load a dataset YAML file into typed Pydantic models.
2. Resolve the configured provider through the provider registry.
3. Generate outputs case by case.
4. Score outputs with task-aware evaluators.
5. Aggregate summary metrics and tag breakdowns.
6. Export JSON, Markdown, and HTML artifacts.

## Evaluation modes

- **QA**: text similarity plus rubric coverage
- **JSON**: lightweight schema validation plus field-level matching
- **RAG**: answer quality plus retrieval hit rate and groundedness

## Design choices

- The project is intentionally **CLI-first** because evaluation jobs often run in CI or notebooks.
- The included **mock provider** keeps the repository deterministic and demo-friendly.
- The **FastAPI app** is optional and wraps the same engine for internal tooling use.
- Reports are generated from simple Jinja templates so they are easy to customize.

## Production extension points

- Add provider adapters under `src/llm_eval_bench/providers/`
- Add task-specific scorers in `metrics.py` or split into scorer modules
- Persist historical benchmark results in a datastore
- Compare current runs against saved baselines in CI

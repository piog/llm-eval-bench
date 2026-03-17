# llm-eval-bench

`llm-eval-bench` is a CLI-first benchmark toolkit for evaluating prompt outputs, model variants, and retrieval-augmented generation pipelines with reproducible datasets, schema-aware scoring, latency and cost tracking, and production-friendly reports.

## Why this project exists

Teams adopting LLMs quickly run into the same problems:

- prompt changes are hard to compare across runs
- quality checks are often informal and difficult to reproduce
- RAG answers need both answer-level and retrieval-level evaluation
- latency and token cost matter as much as quality in production
- report outputs should be easy to share with product, research, and engineering stakeholders

This repository provides a practical benchmark harness that turns those concerns into a repeatable workflow.

## Features

- **CLI-first workflow** for local benchmarks and CI jobs
- **Dataset-driven evaluations** for prompt tasks, model comparisons, and RAG outputs
- **Schema validation** for expected structured outputs
- **Pluggable scoring** for exact match, rubric-based checks, retrieval hit rate, and groundedness heuristics
- **Latency and cost abstractions** for provider-agnostic tracking
- **Markdown and HTML reports** for sharing results
- **Optional FastAPI service** for turning the runner into an internal evaluation endpoint
- **Test suite and sample fixtures** for extension and onboarding

## Project layout

```text
llm-eval-bench/
├── src/llm_eval_bench/
│   ├── cli.py
│   ├── app.py
│   ├── engine.py
│   ├── metrics.py
│   ├── models.py
│   ├── reporting/
│   ├── providers/
│   └── schemas/
├── tests/
├── examples/
├── reports/
└── sample_dataset.yaml
```

## Quickstart

### 1. Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev,api]'
```

### 2. Run the sample benchmark

```bash
llm-eval-bench run sample_dataset.yaml --output reports/sample_run
```

### 3. Inspect the generated reports

```bash
cat reports/sample_run/report.md
python -m http.server --directory reports/sample_run 8000
```

Then open `http://localhost:8000/report.html`.

## Dataset format

A dataset is defined in YAML and contains metadata plus one or more cases.

```yaml
name: support-bot-regression
provider:
  name: mock
  model: baseline-v1
cases:
  - id: concise-refund-answer
    kind: qa
    input: "What is the refund window?"
    expected_text: "Refunds are available within 30 days of purchase."
    tags: [policy, customer-support]
```

### Supported case types

- `qa`: compares generated text against an expected answer
- `json`: validates generated JSON against an expected schema and optional required values
- `rag`: evaluates answer quality and whether the expected evidence appears in retrieved contexts

## CLI usage

### Run a benchmark

```bash
llm-eval-bench run sample_dataset.yaml --output reports/local
```

### Print summary without writing reports

```bash
llm-eval-bench run sample_dataset.yaml --no-write
```

### Launch the API

```bash
uvicorn llm_eval_bench.app:app --reload
```

POST a dataset file to `/evaluate` or inspect `/health`.

## Scoring model

Each case produces a normalized score from `0.0` to `1.0` plus detailed metrics.

Current built-in metrics include:

- `exact_match`
- `token_overlap`
- `json_schema_valid`
- `required_fields_present`
- `groundedness`
- `retrieval_hit_rate`
- `latency_ms`
- `estimated_cost_usd`

The engine also aggregates:

- average score
- pass rate
- average latency
- total estimated cost
- per-tag breakdowns

## Provider abstraction

The default provider is a deterministic mock implementation so the repository runs out of the box. Real providers can be added behind the `BaseProvider` interface without changing datasets, reports, or summary logic.

## API example

```bash
curl -X POST http://127.0.0.1:8000/evaluate \
  -F dataset=@sample_dataset.yaml
```

The response includes the full benchmark result as JSON.

## Development

```bash
make install
make test
make lint
make report
```

## Extending the project

Typical next steps for a production team:

1. implement provider adapters for OpenAI, Anthropic, local vLLM, or internal gateways
2. replace heuristic scorers with LLM-as-judge or task-specific validators
3. store benchmark history in a database or object storage
4. integrate the CLI into CI for regression checks on prompt and retrieval changes

## Docker

```bash
docker build -t llm-eval-bench .
docker run --rm -p 8000:8000 llm-eval-bench
```

## License

MIT

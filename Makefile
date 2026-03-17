.PHONY: install test lint format report run api clean

install:
	python -m pip install -e '.[dev,api]'

test:
	pytest --cov=llm_eval_bench --cov-report=term-missing

lint:
	ruff check src tests
	mypy src

format:
	ruff format src tests

report:
	llm-eval-bench run sample_dataset.yaml --output reports/sample_run

run:
	llm-eval-bench run sample_dataset.yaml --output reports/local

api:
	uvicorn llm_eval_bench.app:app --host 0.0.0.0 --port 8000

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache dist build *.egg-info reports/local reports/sample_run

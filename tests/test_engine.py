from pathlib import Path

from llm_eval_bench.engine import BenchmarkEngine
from llm_eval_bench.io import load_dataset
from llm_eval_bench.reporting import render_html, render_markdown


def test_sample_dataset_runs() -> None:
    dataset = load_dataset(Path("sample_dataset.yaml"))
    result = BenchmarkEngine().run(dataset)

    assert result.summary.total_cases == 3
    assert result.summary.average_score > 0.9
    assert all(case.passed for case in result.cases)


def test_reports_render() -> None:
    dataset = load_dataset(Path("sample_dataset.yaml"))
    result = BenchmarkEngine().run(dataset)

    markdown = render_markdown(result)
    html = render_html(result)

    assert "Benchmark Report" in markdown
    assert "<html" in html
    assert result.cases[0].case_id in html

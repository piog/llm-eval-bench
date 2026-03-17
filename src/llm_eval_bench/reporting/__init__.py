from __future__ import annotations

from pathlib import Path

from jinja2 import Template

from llm_eval_bench.models import BenchmarkResult
from llm_eval_bench.reporting.templates import HTML_TEMPLATE, MARKDOWN_TEMPLATE


def render_markdown(result: BenchmarkResult) -> str:
    return Template(MARKDOWN_TEMPLATE).render(summary=result.summary, cases=result.cases)


def render_html(result: BenchmarkResult) -> str:
    return Template(HTML_TEMPLATE).render(summary=result.summary, cases=result.cases)


def write_reports(result: BenchmarkResult, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_dir.joinpath("report.md").write_text(render_markdown(result), encoding="utf-8")
    output_dir.joinpath("report.html").write_text(render_html(result), encoding="utf-8")
    result.write_json(output_dir / "result.json")

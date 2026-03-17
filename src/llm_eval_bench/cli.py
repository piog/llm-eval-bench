from __future__ import annotations

import argparse
from pathlib import Path

from rich.console import Console
from rich.table import Table

from llm_eval_bench.engine import BenchmarkEngine
from llm_eval_bench.io import load_dataset
from llm_eval_bench.reporting import write_reports

console = Console()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="llm-eval-bench", description="Evaluate LLM outputs against datasets")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run a benchmark dataset")
    run_parser.add_argument("dataset", type=Path, help="Path to a dataset YAML file")
    run_parser.add_argument("--output", type=Path, default=Path("reports/latest"), help="Directory for generated reports")
    run_parser.add_argument("--no-write", action="store_true", help="Skip writing report artifacts")

    return parser


def print_summary(result: object) -> None:
    from llm_eval_bench.models import BenchmarkResult

    benchmark = result if isinstance(result, BenchmarkResult) else None
    if benchmark is None:
        raise TypeError("Expected BenchmarkResult")

    table = Table(title=f"Benchmark Summary: {benchmark.summary.dataset_name}")
    table.add_column("Metric")
    table.add_column("Value")
    table.add_row("Provider", benchmark.summary.provider_name)
    table.add_row("Model", benchmark.summary.model)
    table.add_row("Total cases", str(benchmark.summary.total_cases))
    table.add_row("Pass rate", f"{benchmark.summary.pass_rate * 100:.2f}%")
    table.add_row("Average score", f"{benchmark.summary.average_score:.3f}")
    table.add_row("Average latency", f"{benchmark.summary.average_latency_ms:.2f} ms")
    table.add_row("Total estimated cost", f"${benchmark.summary.total_estimated_cost_usd:.6f}")
    console.print(table)


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "run":
        dataset = load_dataset(args.dataset)
        result = BenchmarkEngine().run(dataset)
        print_summary(result)
        if not args.no_write:
            write_reports(result, args.output)
            console.print(f"Wrote reports to [bold]{args.output}[/bold]")


if __name__ == "__main__":
    main()

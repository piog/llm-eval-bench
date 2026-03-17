from __future__ import annotations

from collections import defaultdict

from llm_eval_bench.metrics import (
    exact_match,
    groundedness,
    required_field_match,
    retrieval_hit_rate,
    rubric_coverage,
    schema_validation,
    token_overlap,
    try_parse_json,
)
from llm_eval_bench.models import BenchmarkResult, CaseResult, EvalCase, EvalDataset, SummaryResult
from llm_eval_bench.providers import get_provider


class BenchmarkEngine:
    def run(self, dataset: EvalDataset) -> BenchmarkResult:
        provider = get_provider(dataset.provider)
        results: list[CaseResult] = []

        for case in dataset.cases:
            response = provider.generate(case)
            results.append(self._score_case(case, response))

        summary = self._build_summary(dataset, results)
        return BenchmarkResult(summary=summary, cases=results)

    def _score_case(self, case: EvalCase, response: object) -> CaseResult:
        from llm_eval_bench.models import ProviderResponse

        provider_response = response if isinstance(response, ProviderResponse) else None
        if provider_response is None:
            raise TypeError("response must be ProviderResponse")

        metrics: dict[str, float | bool] = {
            "latency_ms": provider_response.latency_ms,
            "estimated_cost_usd": provider_response.cost_usd,
        }

        if case.kind == "json":
            actual_json = provider_response.json_output or try_parse_json(provider_response.text)
            schema_valid, schema_score = schema_validation(case.eval_schema, actual_json)
            field_match = required_field_match(case.expected_json or {}, actual_json)
            score = round((schema_score * 0.5) + (field_match * 0.5), 4)
            metrics.update(
                {
                    "json_schema_valid": schema_valid,
                    "required_fields_present": field_match,
                }
            )
        else:
            actual_json = None
            overlap = token_overlap(case.expected_text or "", provider_response.text)
            exact = exact_match(case.expected_text or "", provider_response.text)
            rubric = rubric_coverage(case.rubric.must_include, provider_response.text)
            score_parts = [overlap * 0.5, exact * 0.3, rubric * 0.2]
            metrics.update(
                {
                    "token_overlap": overlap,
                    "exact_match": exact,
                    "rubric_coverage": rubric,
                }
            )
            if case.kind == "rag":
                contexts = [item.text for item in provider_response.contexts]
                grounded = groundedness(provider_response.text, contexts)
                retrieval = retrieval_hit_rate(case.expected_context_keywords, contexts)
                metrics.update(
                    {
                        "groundedness": grounded,
                        "retrieval_hit_rate": retrieval,
                    }
                )
                score_parts.extend([grounded * 0.2, retrieval * 0.2])
                score = round(sum(score_parts) / 1.4, 4)
            else:
                score = round(sum(score_parts), 4)

        passed = score >= 0.75
        return CaseResult(
            case_id=case.id,
            kind=case.kind,
            input=case.input,
            expected_text=case.expected_text,
            actual_text=provider_response.text,
            expected_json=case.expected_json,
            actual_json=actual_json,
            score=score,
            passed=passed,
            metrics=metrics,
            tags=case.tags,
            model=provider_response.model,
            latency_ms=provider_response.latency_ms,
            estimated_cost_usd=provider_response.cost_usd,
        )

    def _build_summary(self, dataset: EvalDataset, results: list[CaseResult]) -> SummaryResult:
        total_cases = len(results)
        average_score = sum(result.score for result in results) / total_cases
        pass_rate = sum(result.passed for result in results) / total_cases
        average_latency = sum(result.latency_ms for result in results) / total_cases
        total_cost = sum(result.estimated_cost_usd for result in results)

        tag_scores: defaultdict[str, list[float]] = defaultdict(list)
        for result in results:
            for tag in result.tags:
                tag_scores[tag].append(result.score)

        tag_breakdown = {
            tag: round(sum(scores) / len(scores), 4)
            for tag, scores in sorted(tag_scores.items(), key=lambda item: item[0])
        }

        return SummaryResult(
            dataset_name=dataset.name,
            provider_name=dataset.provider.name,
            model=dataset.provider.model,
            total_cases=total_cases,
            pass_rate=round(pass_rate, 4),
            average_score=round(average_score, 4),
            average_latency_ms=round(average_latency, 2),
            total_estimated_cost_usd=round(total_cost, 6),
            tag_breakdown=tag_breakdown,
        )

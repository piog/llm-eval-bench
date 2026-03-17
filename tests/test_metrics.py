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


def test_text_metrics() -> None:
    assert exact_match("Hello world", "hello world") == 1.0
    assert token_overlap("retry with backoff", "please retry with exponential backoff") >= 0.66
    assert rubric_coverage(["retry", "backoff"], "retry with exponential backoff") == 1.0


def test_groundedness_and_retrieval() -> None:
    grounded = groundedness(
        "clients should retry with exponential backoff",
        ["the docs say clients should retry with exponential backoff"],
    )
    assert grounded > 0.8
    assert retrieval_hit_rate(["429", "Retry-After"], ["Respect 429 and Retry-After headers"]) == 1.0


def test_schema_validation_and_json_parsing() -> None:
    schema = {
        "type": "object",
        "required": ["issue_type", "priority"],
        "properties": {
            "issue_type": {"type": "string"},
            "priority": {"type": "string"},
        },
    }
    payload = {"issue_type": "outage", "priority": "high"}
    valid, score = schema_validation(schema, payload)
    assert valid is True
    assert score == 1.0
    assert required_field_match(payload, payload) == 1.0
    assert try_parse_json('{"issue_type": "outage"}') == {"issue_type": "outage"}

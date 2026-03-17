from __future__ import annotations

import json
from collections.abc import Iterable
from typing import Any


def normalize_text(text: str) -> str:
    return " ".join(text.lower().split())


def exact_match(expected: str, actual: str) -> float:
    return float(normalize_text(expected) == normalize_text(actual))


def token_overlap(expected: str, actual: str) -> float:
    expected_tokens = set(normalize_text(expected).split())
    actual_tokens = set(normalize_text(actual).split())
    if not expected_tokens:
        return 0.0
    return len(expected_tokens & actual_tokens) / len(expected_tokens)


def rubric_coverage(must_include: Iterable[str], actual: str) -> float:
    items = list(must_include)
    if not items:
        return 1.0
    normalized_actual = normalize_text(actual)
    hits = sum(1 for item in items if normalize_text(item) in normalized_actual)
    return hits / len(items)


def groundedness(actual: str, contexts: Iterable[str]) -> float:
    actual_tokens = set(normalize_text(actual).split())
    context_tokens = set()
    for context in contexts:
        context_tokens.update(normalize_text(context).split())
    if not actual_tokens:
        return 0.0
    return len(actual_tokens & context_tokens) / len(actual_tokens)


def retrieval_hit_rate(expected_keywords: Iterable[str], contexts: Iterable[str]) -> float:
    keywords = list(expected_keywords)
    if not keywords:
        return 1.0
    joined_context = normalize_text(" ".join(contexts))
    hits = sum(1 for keyword in keywords if normalize_text(keyword) in joined_context)
    return hits / len(keywords)


def schema_validation(schema: dict[str, Any] | None, payload: dict[str, Any] | None) -> tuple[bool, float]:
    if payload is None:
        return False, 0.0
    if schema is None:
        return True, 1.0

    required = schema.get("required", [])
    properties = schema.get("properties", {})

    required_ok = all(key in payload for key in required)
    type_ok = True
    for key, rules in properties.items():
        if key not in payload:
            continue
        expected_type = rules.get("type")
        value = payload[key]
        if expected_type == "string" and not isinstance(value, str):
            type_ok = False
        elif expected_type == "number" and not isinstance(value, (int, float)):
            type_ok = False
        elif expected_type == "object" and not isinstance(value, dict):
            type_ok = False
        elif expected_type == "array" and not isinstance(value, list):
            type_ok = False

    valid = required_ok and type_ok
    return valid, float(valid)


def required_field_match(expected: dict[str, Any], actual: dict[str, Any] | None) -> float:
    if actual is None:
        return 0.0
    if not expected:
        return 1.0
    matches = sum(1 for key, value in expected.items() if actual.get(key) == value)
    return matches / len(expected)


def try_parse_json(text: str) -> dict[str, Any] | None:
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        return None
    return payload if isinstance(payload, dict) else None

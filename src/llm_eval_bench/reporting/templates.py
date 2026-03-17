MARKDOWN_TEMPLATE = """# Benchmark Report: {{ summary.dataset_name }}

- Provider: `{{ summary.provider_name }}`
- Model: `{{ summary.model }}`
- Total cases: **{{ summary.total_cases }}**
- Pass rate: **{{ '%.2f'|format(summary.pass_rate * 100) }}%**
- Average score: **{{ '%.3f'|format(summary.average_score) }}**
- Average latency: **{{ '%.2f'|format(summary.average_latency_ms) }} ms**
- Total estimated cost: **${{ '%.6f'|format(summary.total_estimated_cost_usd) }}**

## Tag breakdown
{% for tag, score in summary.tag_breakdown.items() %}
- `{{ tag }}`: {{ '%.3f'|format(score) }}
{% endfor %}

## Case results
{% for case in cases %}
### {{ case.case_id }}

- Kind: `{{ case.kind }}`
- Score: **{{ '%.3f'|format(case.score) }}**
- Passed: **{{ case.passed }}**
- Latency: **{{ '%.2f'|format(case.latency_ms) }} ms**
- Estimated cost: **${{ '%.6f'|format(case.estimated_cost_usd) }}**
- Tags: {% if case.tags %}{{ case.tags|join(', ') }}{% else %}none{% endif %}

**Input**

```text
{{ case.input }}
```

**Actual output**

```text
{{ case.actual_text }}
```

**Metrics**

{% for key, value in case.metrics.items() %}
- `{{ key }}`: `{{ value }}`
{% endfor %}

{% endfor %}
"""

HTML_TEMPLATE = """<!doctype html>
<html lang=\"en\">
  <head>
    <meta charset=\"utf-8\" />
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
    <title>Benchmark Report - {{ summary.dataset_name }}</title>
    <style>
      body { font-family: Inter, Arial, sans-serif; margin: 2rem auto; max-width: 1100px; color: #172033; }
      h1, h2, h3 { color: #0b5fff; }
      .grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem; }
      .card { border: 1px solid #d9e2f2; border-radius: 12px; padding: 1rem; background: #f9fbff; }
      table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
      th, td { border-bottom: 1px solid #e5e7eb; padding: 0.75rem; text-align: left; vertical-align: top; }
      .pass { color: #0f9d58; font-weight: 700; }
      .fail { color: #d93025; font-weight: 700; }
      code, pre { background: #f3f6fb; border-radius: 8px; }
      pre { padding: 1rem; overflow: auto; }
    </style>
  </head>
  <body>
    <h1>Benchmark Report: {{ summary.dataset_name }}</h1>
    <div class=\"grid\">
      <div class=\"card\"><strong>Provider</strong><div>{{ summary.provider_name }}</div></div>
      <div class=\"card\"><strong>Model</strong><div>{{ summary.model }}</div></div>
      <div class=\"card\"><strong>Pass rate</strong><div>{{ '%.2f'|format(summary.pass_rate * 100) }}%</div></div>
      <div class=\"card\"><strong>Average latency</strong><div>{{ '%.2f'|format(summary.average_latency_ms) }} ms</div></div>
    </div>

    <h2>Tag breakdown</h2>
    <ul>
      {% for tag, score in summary.tag_breakdown.items() %}
      <li><code>{{ tag }}</code>: {{ '%.3f'|format(score) }}</li>
      {% endfor %}
    </ul>

    <h2>Cases</h2>
    <table>
      <thead>
        <tr>
          <th>Case</th>
          <th>Kind</th>
          <th>Score</th>
          <th>Status</th>
          <th>Latency</th>
          <th>Cost</th>
        </tr>
      </thead>
      <tbody>
        {% for case in cases %}
        <tr>
          <td>{{ case.case_id }}</td>
          <td>{{ case.kind }}</td>
          <td>{{ '%.3f'|format(case.score) }}</td>
          <td class=\"{{ 'pass' if case.passed else 'fail' }}\">{{ 'PASS' if case.passed else 'FAIL' }}</td>
          <td>{{ '%.2f'|format(case.latency_ms) }} ms</td>
          <td>${{ '%.6f'|format(case.estimated_cost_usd) }}</td>
        </tr>
        <tr>
          <td colspan=\"6\">
            <strong>Input</strong>
            <pre>{{ case.input }}</pre>
            <strong>Output</strong>
            <pre>{{ case.actual_text }}</pre>
            <strong>Metrics</strong>
            <ul>
              {% for key, value in case.metrics.items() %}
              <li><code>{{ key }}</code>: {{ value }}</li>
              {% endfor %}
            </ul>
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </body>
</html>
"""

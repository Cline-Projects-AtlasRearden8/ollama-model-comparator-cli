# Ollama/Model Comparator CLI

Benchmark any Ollama or OpenAI-compatible model endpoint with latency, token-speed, token-count, and JSON-validity reports. Designed for developers comparing models side‑side.

## Usage

Copy-paste commands to benchmark a model:

### Benchmark local Ollama model

```bash
python -m comparator \
  --endpoint http://localhost:11434/api/generate \
  --model llama3 \
  --prompt "Once upon a time" \
  --iterations 5
```

### Benchmark OpenAI-compatible endpoint

```bash
python -m comparator \
  --endpoint https://api.openai.com/v1/chat/completions \
  --model gpt-4o-mini \
  --prompt "What is capital of France?" \
  --iterations 3
```

### Output

Report saved to `benchmark_report.json` with structure:

```json
{
  "summary": {
    "total_iterations": 5,
    "avg_latency_ms": 450.23,
    "min_latency_ms": 398.10,
    "max_latency_ms": 521.45,
    "avg_token_count": 12,
    "avg_token_speed_tokens_sec": 25.0,
    "json_valid_rate": 1.0
  },
  "results": [
    {
      "iteration": 1,
      "latency_ms": 420.50,
      "token_count": 10,
      "token_speed_tokens_sec": 23.80,
      "json_valid": true,
      "raw_response": "Once..."
    }
  ]
}
```

## Installation

No external dependencies required beyond Python 3.x and the model runtime (Ollama or OpenAI-compatible API). The tool uses only stdlib modules (`argparse`, `json`, `time`, `urllib.request`).

## Development

Run the existing test suite:

```bash
pytest
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC
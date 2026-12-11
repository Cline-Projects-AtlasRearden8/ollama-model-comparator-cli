# Ollama/Model Comparator CLI - STATUS

## What was built

A Python CLI tool for benchmarking any Ollama or OpenAI-compatible model endpoint. The tool measures and reports:

- **Latency** (ms) per iteration
- **Token speed** (tokens/sec) per iteration
- **Token count** per response
- **JSON validity** per response

Generates a clean JSON report file with summary statistics (average, min, max, valid rate). Supports configurable endpoints via `--endpoint` flag for both Ollama and OpenAI-compatible APIs.

## How to run

```bash
# Benchmark a local Ollama model
python -m comparator \
  --endpoint http://localhost:11434/api/generate \
  --model llama3 \
  --prompt "Once upon a time" \
  --iterations 5

# Benchmark an OpenAI-compatible endpoint
python -m comparator \
  --endpoint https://api.openai.com/v1/chat/completions \
  --model gpt-4o-mini \
  --prompt "What is capital of France?" \
  --iterations 3
```

Output is saved to `benchmark_report.json` by default.

## Verification results

- All 11 pytest tests pass:
  - TestCountTokens: 2 tests (basic count, empty string)
  - TestIsValidJSON: 2 tests (valid and invalid JSON)
  - TestParseArgs: 3 tests (required args, default iterations, custom iterations)
  - TestGenerateReport: 1 test (report structure)
  - TestBenchmarkEndpointOllama: 1 test (result structure)
  - TestMainFunction: 1 test (--help raises SystemExit)
  - TestReportWriting: 1 test (write and read JSON report)

- CLI help works: `python -m comparator --help` displays usage
- MIT LICENSE file present with copyright: "Copyright (c) 2026 Asdale Dynamics, LLC"
- README.md has Usage section with copy-paste commands for both Ollama and OpenAI-compatible endpoints

## Known gaps

- Requires a running Ollama server or valid OpenAI-compatible API endpoint to perform actual benchmarking
- Token counting uses a rough approximation (1 token ≈ 4 characters); for production use, consider integrating `tiktoken`
- OpenAI-compatible endpoint benchmarking does not include authentication headers (add `Authorization` header as needed for your API)
- Only supports text prompts; chat template variations for different models are not supported
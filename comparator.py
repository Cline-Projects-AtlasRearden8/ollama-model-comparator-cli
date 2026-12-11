#!/usr/bin/env python3
"""Ollama/Model Comparator CLI - Benchmark any Ollama or OpenAI-compatible endpoint."""

import argparse
import json
import time
import sys
from typing import Any, Dict, List, Optional


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Benchmark Ollama or OpenAI-compatible model endpoints."
    )
    parser.add_argument(
        "--endpoint",
        required=True,
        help="API endpoint URL (e.g. http://localhost:11434/api/generate or https://api.openai.com/v1/chat/completions)",
    )
    parser.add_argument(
        "--model",
        required=True,
        help="Model name to benchmark",
    )
    parser.add_argument(
        "--prompt",
        required=True,
        help="Prompt or chat prompt to send to the model",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=5,
        help="Number of iterations to run (default: 5)",
    )
    parser.add_argument(
        "--output",
        default="benchmark_report.json",
        help="Output file for the JSON report (default: benchmark_report.json)",
    )
    return parser.parse_args(argv)


def count_tokens(text: str, model_name: str = "gpt-3.5-turbo") -> int:
    """Rough token counting."""
    return len(text) // 4 + len(text.split())


def benchmark_endpoint(
    endpoint: str, model: str, prompt: str, iterations: int = 5
) -> List[Dict[str, Any]]:
    results = []
    for i in range(iterations):
        start_time = time.time()
        is_openai = endpoint.startswith("https://") or "v1/" in endpoint
        if is_openai:
            result = _call_openai_endpoint(endpoint, model, prompt)
        else:
            result = _call_ollama_endpoint(endpoint, model, prompt)
        elapsed = time.time() - start_time
        token_count = count_tokens(result.get("response", ""), model)
        token_speed = token_count / elapsed if elapsed > 0 else 0
        is_valid_json = _is_valid_json(result.get("response", ""))
        results.append(
            {
                "iteration": i + 1,
                "latency_ms": round(elapsed * 1000, 2),
                "token_count": token_count,
                "token_speed_tokens_sec": round(token_speed, 2),
                "json_valid": is_valid_json,
                "raw_response": result.get("response", "")[:200],
            }
        )
    return results


def _call_ollama_endpoint(endpoint: str, model: str, prompt: str) -> Dict[str, Any]:
    import urllib.request
    payload = {"model": model, "prompt": prompt, "stream": False}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req) as response:
        raw = response.read().decode("utf-8")
        parsed = json.loads(raw)
        return parsed


def _call_openai_endpoint(endpoint: str, model: str, prompt: str) -> Dict[str, Any]:
    import urllib.request
    if "/chat/completions" in endpoint:
        messages = [{"role": "user", "content": prompt}]
        payload = {"model": model, "messages": messages, "temperature": 0.7}
    else:
        payload = {"model": model, "prompt": prompt, "temperature": 0.7}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req) as response:
        raw = response.read().decode("utf-8")
        parsed = json.loads(raw)
        return parsed


def _is_valid_json(text: str) -> bool:
    try:
        json.loads(text)
        return True
    except (json.JSONDecodeError, ValueError):
        return False


def generate_report(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    latencies = [r["latency_ms"] for r in results]
    token_counts = [r["token_count"] for r in results]
    token_speeds = [r["token_speed_tokens_sec"] for r in results]
    report = {
        "summary": {
            "total_iterations": len(results),
            "avg_latency_ms": round(sum(latencies) / len(latencies), 2),
            "min_latency_ms": min(latencies),
            "max_latency_ms": max(latencies),
            "avg_token_count": round(sum(token_counts) / len(token_counts), 2),
            "avg_token_speed_tokens_sec": round(sum(token_speeds) / len(token_speeds), 2),
            "json_valid_rate": round(
                sum(1 for r in results if r["json_valid"]) / len(results), 2
            ),
        },
        "results": results,
    }
    return report


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    print(f"Benchmarking model '{args.model}' on endpoint '{args.endpoint}'")
    print(f"Iterations: {args.iterations}")
    print("-" * 40)
    results = benchmark_endpoint(args.endpoint, args.model, args.prompt, args.iterations)
    report = generate_report(results)
    with open(args.output, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Report written to {args.output}")
    print("-" * 40)
    print(f"Avg Latency: {report['summary']['avg_latency_ms']} ms")
    print(f"Avg Token Speed: {report['summary']['avg_token_speed_tokens_sec']} tokens/sec")
    print(f"JSON Valid Rate: {report['summary']['json_valid_rate']}")
    print(f"Avg Token Count: {report['summary']['avg_token_count']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

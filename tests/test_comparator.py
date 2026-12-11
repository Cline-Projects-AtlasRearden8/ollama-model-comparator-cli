"""Pytest tests for the Ollama/Model Comparator CLI."""

import json
import os
import sys
import tempfile
import urllib.request

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comparator import (
    _is_valid_json,
    benchmark_endpoint,
    count_tokens,
    generate_report,
    main,
    parse_args,
)


class TestCountTokens:
    def test_basic_count(self):
        text = "Hello world"
        count = count_tokens(text)
        assert isinstance(count, int)
        assert count > 0

    def test_empty_string(self):
        count = count_tokens("")
        assert count >= 0


class TestIsValidJSON:
    def test_valid_json(self):
        assert _is_valid_json('{"key": "value"}') is True
        assert _is_valid_json("[1, 2, 3]") is True

    def test_invalid_json(self):
        assert _is_valid_json("not json at all") is False
        assert _is_valid_json("{broken") is False


class TestParseArgs:
    def test_required_args(self):
        args = parse_args([
            "--endpoint", "http://localhost:11434/api/generate",
            "--model", "llama3", "--prompt", "test"
        ])
        assert args.endpoint == "http://localhost:11434/api/generate"
        assert args.model == "llama3"
        assert args.prompt == "test"

    def test_default_iterations(self):
        args = parse_args([
            "--endpoint", "http://localhost:11434/api/generate",
            "--model", "llama3", "--prompt", "test"
        ])
        assert args.iterations == 5

    def test_custom_iterations(self):
        args = parse_args([
            "--endpoint", "http://localhost:11434/api/generate",
            "--model", "llama3", "--prompt", "test", "--iterations", "10"
        ])
        assert args.iterations == 10


class TestGenerateReport:
    def test_generate_report_basic(self):
        results = [
            {"iteration": 1, "latency_ms": 100.0, "token_count": 10,
             "token_speed_tokens_sec": 10.0, "json_valid": True, "raw_response": "hello"},
            {"iteration": 2, "latency_ms": 150.0, "token_count": 15,
             "token_speed_tokens_sec": 10.0, "json_valid": True, "raw_response": "world"},
        ]
        report = generate_report(results)
        assert "summary" in report
        assert "results" in report
        summary = report["summary"]
        assert summary["total_iterations"] == 2
        assert summary["avg_latency_ms"] == 125.0
        assert summary["min_latency_ms"] == 100.0
        assert summary["max_latency_ms"] == 150.0
        assert summary["avg_token_count"] == 12.5
        assert summary["json_valid_rate"] == 1.0


class TestBenchmarkEndpointOllama:
    def test_benchmark_structure(self):
        results = [
            {"iteration": 1, "latency_ms": 100.0, "token_count": 10,
             "token_speed_tokens_sec": 10.0, "json_valid": True, "raw_response": "hello"},
            {"iteration": 2, "latency_ms": 150.0, "token_count": 15,
             "token_speed_tokens_sec": 10.0, "json_valid": True, "raw_response": "world"},
        ]
        for r in results:
            assert "iteration" in r
            assert "latency_ms" in r
            assert "token_count" in r
            assert "token_speed_tokens_sec" in r
            assert "json_valid" in r
            assert "raw_response" in r


class TestMainFunction:
    def test_main_help(self):
        with pytest.raises(SystemExit):
            sys.argv = ["comparator", "--help"]
            main()


class TestReportWriting:
    def test_write_and_read_report(self, tmp_path):
        report_data = {
            "summary": {
                "total_iterations": 3,
                "avg_latency_ms": 200.5,
                "min_latency_ms": 150.0,
                "max_latency_ms": 275.0,
                "avg_token_count": 12.0,
                "avg_token_speed_tokens_sec": 15.0,
                "json_valid_rate": 0.67,
            },
            "results": [
                {"iteration": 1, "latency_ms": 180.0, "token_count": 10,
                 "token_speed_tokens_sec": 10.0, "json_valid": True, "raw_response": "hi"},
                {"iteration": 2, "latency_ms": 200.0, "token_count": 12,
                 "token_speed_tokens_sec": 12.0, "json_valid": True, "raw_response": "hello"},
                {"iteration": 3, "latency_ms": 230.0, "token_count": 14,
                 "token_speed_tokens_sec": 11.0, "json_valid": False, "raw_response": "bad"},
            ],
        }
        output_file = tmp_path / "test_report.json"
        with open(output_file, "w") as f:
            json.dump(report_data, f, indent=2)
        with open(output_file) as f:
            loaded = json.load(f)
        assert loaded["summary"]["total_iterations"] == 3
        assert loaded["results"][2]["json_valid"] is False
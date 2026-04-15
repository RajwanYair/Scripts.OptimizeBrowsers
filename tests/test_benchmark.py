"""Tests for benchmark module."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from optimize_browsers.config.models import BrowserName
from optimize_browsers.core.benchmark import (
    BasemarkRunner,
    BenchmarkComparison,
    BenchmarkResult,
    BenchmarkType,
    JetStreamRunner,
    SpeedometerRunner,
    compare_results,
    get_benchmark_runner,
    load_results,
    save_results,
)


class TestBenchmarkResult:
    """Test BenchmarkResult dataclass."""

    def test_to_dict(self):
        """Test converting result to dictionary."""
        result = BenchmarkResult(
            benchmark=BenchmarkType.SPEEDOMETER,
            browser=BrowserName.EDGE,
            score=150.5,
            timestamp=datetime(2026, 1, 1, 12, 0, 0),
            details={"test": "data"},
        )

        result_dict = result.to_dict()

        assert result_dict["benchmark"] == "speedometer"
        assert result_dict["browser"] == "edge"
        assert result_dict["score"] == 150.5
        assert result_dict["details"] == {"test": "data"}
        assert result_dict["error"] is None

    def test_from_dict(self):
        """Test creating result from dictionary."""
        data = {
            "benchmark": "speedometer",
            "browser": "edge",
            "score": 150.5,
            "timestamp": "2026-01-01T12:00:00",
            "details": {"test": "data"},
            "error": None,
        }

        result = BenchmarkResult.from_dict(data)

        assert result.benchmark == BenchmarkType.SPEEDOMETER
        assert result.browser == BrowserName.EDGE
        assert result.score == 150.5
        assert result.details == {"test": "data"}
        assert result.error is None


class TestBenchmarkComparison:
    """Test BenchmarkComparison dataclass."""

    def test_from_results_improvement(self):
        """Test creating comparison showing improvement."""
        before = BenchmarkResult(
            benchmark=BenchmarkType.SPEEDOMETER,
            browser=BrowserName.EDGE,
            score=100.0,
            timestamp=datetime.now(),
        )
        after = BenchmarkResult(
            benchmark=BenchmarkType.SPEEDOMETER,
            browser=BrowserName.EDGE,
            score=120.0,
            timestamp=datetime.now(),
        )

        comparison = BenchmarkComparison.from_results(before, after)

        assert comparison.before_score == 100.0
        assert comparison.after_score == 120.0
        assert comparison.improvement == 20.0
        assert comparison.improvement_percent == 20.0

    def test_from_results_regression(self):
        """Test creating comparison showing regression."""
        before = BenchmarkResult(
            benchmark=BenchmarkType.JETSTREAM,
            browser=BrowserName.CHROME,
            score=200.0,
            timestamp=datetime.now(),
        )
        after = BenchmarkResult(
            benchmark=BenchmarkType.JETSTREAM,
            browser=BrowserName.CHROME,
            score=180.0,
            timestamp=datetime.now(),
        )

        comparison = BenchmarkComparison.from_results(before, after)

        assert comparison.improvement == -20.0
        assert comparison.improvement_percent == -10.0

    def test_from_results_mismatched_benchmark(self):
        """Test error when benchmarks don't match."""
        before = BenchmarkResult(
            benchmark=BenchmarkType.SPEEDOMETER,
            browser=BrowserName.EDGE,
            score=100.0,
            timestamp=datetime.now(),
        )
        after = BenchmarkResult(
            benchmark=BenchmarkType.JETSTREAM,
            browser=BrowserName.EDGE,
            score=120.0,
            timestamp=datetime.now(),
        )

        with pytest.raises(ValueError, match="Benchmark types must match"):
            BenchmarkComparison.from_results(before, after)

    def test_from_results_mismatched_browser(self):
        """Test error when browsers don't match."""
        before = BenchmarkResult(
            benchmark=BenchmarkType.SPEEDOMETER,
            browser=BrowserName.EDGE,
            score=100.0,
            timestamp=datetime.now(),
        )
        after = BenchmarkResult(
            benchmark=BenchmarkType.SPEEDOMETER,
            browser=BrowserName.CHROME,
            score=120.0,
            timestamp=datetime.now(),
        )

        with pytest.raises(ValueError, match="Browsers must match"):
            BenchmarkComparison.from_results(before, after)


class TestBenchmarkRunner:
    """Test BenchmarkRunner base class."""

    def test_speedometer_runner_urls(self):
        """Test Speedometer runner returns correct URL."""
        runner = SpeedometerRunner(browser=BrowserName.EDGE, timeout=300)

        assert runner.get_benchmark_url() == "https://browserbench.org/Speedometer3.0/"
        assert runner.get_benchmark_type() == BenchmarkType.SPEEDOMETER

    def test_jetstream_runner_urls(self):
        """Test JetStream runner returns correct URL."""
        runner = JetStreamRunner(browser=BrowserName.CHROME, timeout=600)

        assert runner.get_benchmark_url() == "https://browserbench.org/JetStream2.1/"
        assert runner.get_benchmark_type() == BenchmarkType.JETSTREAM

    def test_basemark_runner_urls(self):
        """Test Basemark runner returns correct URL."""
        runner = BasemarkRunner(browser=BrowserName.FIREFOX, timeout=400)

        assert runner.get_benchmark_url() == "https://web.basemark.com/"
        assert runner.get_benchmark_type() == BenchmarkType.BASEMARK

    def test_parse_speedometer_results(self):
        """Test parsing Speedometer results."""
        runner = SpeedometerRunner(browser=BrowserName.EDGE)

        output = "Test complete. Runs per minute: 150.5 RPM"
        score = runner.parse_results(output)

        assert score == 150.5

    def test_parse_jetstream_results(self):
        """Test parsing JetStream results."""
        runner = JetStreamRunner(browser=BrowserName.CHROME)

        output = "Benchmark complete. Score: 250.3 points"
        score = runner.parse_results(output)

        assert score == 250.3

    def test_parse_basemark_results(self):
        """Test parsing Basemark results."""
        runner = BasemarkRunner(browser=BrowserName.FIREFOX)

        output = "Test finished. Overall Score: 850.7"
        score = runner.parse_results(output)

        assert score == 850.7


class TestBenchmarkFactory:
    """Test benchmark runner factory."""

    def test_get_speedometer_runner(self):
        """Test getting Speedometer runner."""
        runner = get_benchmark_runner(
            BenchmarkType.SPEEDOMETER, BrowserName.EDGE, timeout=300
        )

        assert isinstance(runner, SpeedometerRunner)
        assert runner.browser == BrowserName.EDGE
        assert runner.timeout == 300

    def test_get_jetstream_runner(self):
        """Test getting JetStream runner."""
        runner = get_benchmark_runner(
            BenchmarkType.JETSTREAM, BrowserName.CHROME, timeout=600
        )

        assert isinstance(runner, JetStreamRunner)
        assert runner.browser == BrowserName.CHROME
        assert runner.timeout == 600

    def test_get_basemark_runner(self):
        """Test getting Basemark runner."""
        runner = get_benchmark_runner(
            BenchmarkType.BASEMARK, BrowserName.FIREFOX, timeout=400
        )

        assert isinstance(runner, BasemarkRunner)
        assert runner.browser == BrowserName.FIREFOX
        assert runner.timeout == 400


class TestResultsPersistence:
    """Test saving and loading results."""

    def test_save_and_load_results(self, tmp_path):
        """Test saving results to file and loading them back."""
        results = [
            BenchmarkResult(
                benchmark=BenchmarkType.SPEEDOMETER,
                browser=BrowserName.EDGE,
                score=150.5,
                timestamp=datetime(2026, 1, 1, 12, 0, 0),
                details={"platform": "Windows"},
            ),
            BenchmarkResult(
                benchmark=BenchmarkType.JETSTREAM,
                browser=BrowserName.CHROME,
                score=250.3,
                timestamp=datetime(2026, 1, 1, 12, 15, 0),
                error=None,
            ),
        ]

        output_file = tmp_path / "results.json"
        save_results(results, output_file)

        assert output_file.exists()

        loaded_results = load_results(output_file)

        assert len(loaded_results) == 2
        assert loaded_results[0].benchmark == BenchmarkType.SPEEDOMETER
        assert loaded_results[0].score == 150.5
        assert loaded_results[1].benchmark == BenchmarkType.JETSTREAM
        assert loaded_results[1].score == 250.3

    def test_save_results_creates_directory(self, tmp_path):
        """Test that save_results creates parent directories."""
        output_file = tmp_path / "subdir" / "results.json"
        results = [
            BenchmarkResult(
                benchmark=BenchmarkType.SPEEDOMETER,
                browser=BrowserName.EDGE,
                score=150.5,
                timestamp=datetime.now(),
            )
        ]

        save_results(results, output_file)

        assert output_file.exists()
        assert output_file.parent.exists()


class TestCompareResults:
    """Test result comparison."""

    def test_compare_matching_results(self):
        """Test comparing matching before/after results."""
        before_results = [
            BenchmarkResult(
                benchmark=BenchmarkType.SPEEDOMETER,
                browser=BrowserName.EDGE,
                score=100.0,
                timestamp=datetime.now(),
            ),
            BenchmarkResult(
                benchmark=BenchmarkType.JETSTREAM,
                browser=BrowserName.CHROME,
                score=200.0,
                timestamp=datetime.now(),
            ),
        ]

        after_results = [
            BenchmarkResult(
                benchmark=BenchmarkType.SPEEDOMETER,
                browser=BrowserName.EDGE,
                score=120.0,
                timestamp=datetime.now(),
            ),
            BenchmarkResult(
                benchmark=BenchmarkType.JETSTREAM,
                browser=BrowserName.CHROME,
                score=210.0,
                timestamp=datetime.now(),
            ),
        ]

        comparisons = compare_results(before_results, after_results)

        assert len(comparisons) == 2
        assert comparisons[0].improvement == 20.0
        assert comparisons[0].improvement_percent == 20.0
        assert comparisons[1].improvement == 10.0
        assert comparisons[1].improvement_percent == 5.0

    def test_compare_partial_matches(self):
        """Test comparing when only some results match."""
        before_results = [
            BenchmarkResult(
                benchmark=BenchmarkType.SPEEDOMETER,
                browser=BrowserName.EDGE,
                score=100.0,
                timestamp=datetime.now(),
            ),
            BenchmarkResult(
                benchmark=BenchmarkType.JETSTREAM,
                browser=BrowserName.CHROME,
                score=200.0,
                timestamp=datetime.now(),
            ),
        ]

        after_results = [
            BenchmarkResult(
                benchmark=BenchmarkType.SPEEDOMETER,
                browser=BrowserName.EDGE,
                score=120.0,
                timestamp=datetime.now(),
            ),
            # Different browser - no match
            BenchmarkResult(
                benchmark=BenchmarkType.JETSTREAM,
                browser=BrowserName.FIREFOX,
                score=190.0,
                timestamp=datetime.now(),
            ),
        ]

        comparisons = compare_results(before_results, after_results)

        assert len(comparisons) == 1  # Only Speedometer/Edge matches
        assert comparisons[0].benchmark == BenchmarkType.SPEEDOMETER
        assert comparisons[0].browser == BrowserName.EDGE

    def test_compare_skips_errors(self):
        """Test that results with errors are skipped."""
        before_results = [
            BenchmarkResult(
                benchmark=BenchmarkType.SPEEDOMETER,
                browser=BrowserName.EDGE,
                score=100.0,
                timestamp=datetime.now(),
                error="Test error",
            ),
        ]

        after_results = [
            BenchmarkResult(
                benchmark=BenchmarkType.SPEEDOMETER,
                browser=BrowserName.EDGE,
                score=120.0,
                timestamp=datetime.now(),
            ),
        ]

        comparisons = compare_results(before_results, after_results)

        assert len(comparisons) == 0  # Before result has error, skipped

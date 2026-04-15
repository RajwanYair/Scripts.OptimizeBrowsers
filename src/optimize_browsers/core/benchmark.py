"""Browser benchmark automation for performance comparison.

This module provides automated benchmark execution for popular browser performance
tests including Speedometer, JetStream, and Basemark Web.
"""

from __future__ import annotations

import json
import subprocess
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

from ..config.models import BrowserName


class BenchmarkType(str, Enum):
    """Supported benchmark types."""

    SPEEDOMETER = "speedometer"
    JETSTREAM = "jetstream"
    BASEMARK = "basemark"


@dataclass
class BenchmarkResult:
    """Result from a single benchmark run."""

    benchmark: BenchmarkType
    browser: BrowserName
    score: float
    timestamp: datetime
    details: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "benchmark": self.benchmark.value,
            "browser": self.browser.value,
            "score": self.score,
            "timestamp": self.timestamp.isoformat(),
            "details": self.details,
            "error": self.error,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BenchmarkResult:
        """Create result from dictionary."""
        return cls(
            benchmark=BenchmarkType(data["benchmark"]),
            browser=BrowserName(data["browser"]),
            score=data["score"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            details=data.get("details", {}),
            error=data.get("error"),
        )


@dataclass
class BenchmarkComparison:
    """Comparison between before and after benchmark results."""

    benchmark: BenchmarkType
    browser: BrowserName
    before_score: float
    after_score: float
    improvement: float
    improvement_percent: float
    timestamp: datetime

    def to_dict(self) -> dict[str, Any]:
        """Convert comparison to dictionary."""
        return {
            "benchmark": self.benchmark.value,
            "browser": self.browser.value,
            "before_score": self.before_score,
            "after_score": self.after_score,
            "improvement": self.improvement,
            "improvement_percent": self.improvement_percent,
            "timestamp": self.timestamp.isoformat(),
        }

    @classmethod
    def from_results(
        cls, before: BenchmarkResult, after: BenchmarkResult
    ) -> BenchmarkComparison:
        """Create comparison from before/after results."""
        if before.benchmark != after.benchmark:
            raise ValueError("Benchmark types must match")
        if before.browser != after.browser:
            raise ValueError("Browsers must match")

        improvement = after.score - before.score
        improvement_percent = (
            (improvement / before.score) * 100 if before.score > 0 else 0.0
        )

        return cls(
            benchmark=before.benchmark,
            browser=before.browser,
            before_score=before.score,
            after_score=after.score,
            improvement=improvement,
            improvement_percent=improvement_percent,
            timestamp=datetime.now(),
        )


class BenchmarkRunner(ABC):
    """Abstract base class for benchmark runners."""

    def __init__(self, browser: BrowserName, timeout: int = 300):
        """Initialize benchmark runner.

        Args:
            browser: Browser to benchmark
            timeout: Timeout in seconds for benchmark execution
        """
        self.browser = browser
        self.timeout = timeout

    @abstractmethod
    def get_benchmark_url(self) -> str:
        """Get the URL for the benchmark."""
        pass

    @abstractmethod
    def parse_results(self, output: str) -> float:
        """Parse benchmark output and extract score.

        Args:
            output: Raw output from benchmark

        Returns:
            Benchmark score
        """
        pass

    @abstractmethod
    def get_benchmark_type(self) -> BenchmarkType:
        """Get the benchmark type."""
        pass

    def run(self) -> BenchmarkResult:
        """Run the benchmark and return results.

        Returns:
            Benchmark result with score and details
        """
        start_time = datetime.now()

        try:
            # Get benchmark URL
            url = self.get_benchmark_url()

            # Launch browser and run benchmark
            # This is a placeholder - actual implementation would use Selenium or similar
            score = self._execute_benchmark(url)

            # Parse results
            details = self._collect_details()

            return BenchmarkResult(
                benchmark=self.get_benchmark_type(),
                browser=self.browser,
                score=score,
                timestamp=start_time,
                details=details,
            )

        except Exception as e:
            return BenchmarkResult(
                benchmark=self.get_benchmark_type(),
                browser=self.browser,
                score=0.0,
                timestamp=start_time,
                error=str(e),
            )

    def _execute_benchmark(self, url: str) -> float:
        """Execute benchmark using Selenium WebDriver.

        Args:
            url: Benchmark URL

        Returns:
            Benchmark score
        """
        try:
            from selenium import webdriver
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.support.ui import WebDriverWait
        except ImportError:
            raise ImportError(
                "Selenium is required for benchmark execution. "
                "Install with: pip install selenium"
            )

        driver = None
        try:
            # Get WebDriver for browser
            driver = self._get_webdriver()

            # Navigate to benchmark
            driver.get(url)

            # Wait for benchmark to start and complete
            score = self._wait_for_benchmark_completion(driver)

            return score

        finally:
            if driver:
                driver.quit()

    def _get_webdriver(self):
        """Get Selenium WebDriver for the browser.

        Returns:
            WebDriver instance
        """
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options as ChromeOptions
        from selenium.webdriver.edge.options import Options as EdgeOptions
        from selenium.webdriver.firefox.options import Options as FirefoxOptions

        # Browser-specific WebDriver setup
        if self.browser in [
            BrowserName.EDGE,
            BrowserName.EDGE_DEV,
            BrowserName.EDGE_BETA,
        ]:
            options = EdgeOptions()
            return webdriver.Edge(options=options)

        elif self.browser in [
            BrowserName.CHROME,
            BrowserName.CHROME_BETA,
            BrowserName.CHROME_DEV,
            BrowserName.CHROMIUM,
        ]:
            options = ChromeOptions()
            return webdriver.Chrome(options=options)

        elif self.browser in [
            BrowserName.FIREFOX,
            BrowserName.FIREFOX_DEV,
            BrowserName.WATERFOX,
        ]:
            options = FirefoxOptions()
            return webdriver.Firefox(options=options)

        elif self.browser == BrowserName.BRAVE:
            options = ChromeOptions()
            # Brave uses Chrome driver with custom binary path
            options.binary_location = self._get_brave_binary_path()
            return webdriver.Chrome(options=options)

        else:
            # Default to Chrome driver for Chromium-based browsers
            options = ChromeOptions()
            return webdriver.Chrome(options=options)

    def _get_brave_binary_path(self) -> str:
        """Get Brave browser binary path.

        Returns:
            Path to Brave executable
        """
        import platform

        system = platform.system()
        if system == "Windows":
            return r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
        elif system == "Darwin":  # macOS
            return "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
        else:  # Linux
            return "/usr/bin/brave-browser"

    @abstractmethod
    def _wait_for_benchmark_completion(self, driver) -> float:
        """Wait for benchmark to complete and extract score.

        Args:
            driver: Selenium WebDriver instance

        Returns:
            Benchmark score
        """
        pass

    def _collect_details(self) -> dict[str, Any]:
        """Collect additional details about the run.

        Returns:
            Dictionary of additional details
        """
        return {
            "timeout": self.timeout,
            "platform": self._get_platform_info(),
        }

    def _get_platform_info(self) -> dict[str, str]:
        """Get platform information.

        Returns:
            Dictionary with platform details
        """
        import platform

        return {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        }


class SpeedometerRunner(BenchmarkRunner):
    """Speedometer 3.0 benchmark runner."""

    def get_benchmark_url(self) -> str:
        """Get Speedometer 3.0 URL."""
        return "https://browserbench.org/Speedometer3.0/"

    def get_benchmark_type(self) -> BenchmarkType:
        """Get benchmark type."""
        return BenchmarkType.SPEEDOMETER

    def _wait_for_benchmark_completion(self, driver) -> float:
        """Wait for Speedometer to complete and extract score.

        Args:
            driver: Selenium WebDriver instance

        Returns:
            Speedometer score (runs per minute)
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.support.ui import WebDriverWait

        # Click start button if present
        try:
            start_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, "button#start-button, button.start-button")
                )
            )
            start_button.click()
        except Exception:
            pass  # Button might not exist or already clicked

        # Wait for results (Speedometer typically takes 2-3 minutes)
        try:
            result_element = WebDriverWait(driver, self.timeout).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, ".result-number, #result")
                )
            )
            score_text = result_element.text
            return float(score_text.split()[0])  # Extract number
        except Exception as e:
            raise RuntimeError(f"Failed to get Speedometer results: {e}")

    def parse_results(self, output: str) -> float:
        """Parse Speedometer results.

        Args:
            output: Raw output from benchmark

        Returns:
            Speedometer score (runs per minute)
        """
        try:
            if "Runs per minute:" in output:
                score_str = output.split("Runs per minute:")[1].split()[0]
                return float(score_str)
            return 0.0
        except (IndexError, ValueError):
            return 0.0


class JetStreamRunner(BenchmarkRunner):
    """JetStream 2.1 benchmark runner."""

    def get_benchmark_url(self) -> str:
        """Get JetStream 2.1 URL."""
        return "https://browserbench.org/JetStream2.1/"

    def get_benchmark_type(self) -> BenchmarkType:
        """Get benchmark type."""
        return BenchmarkType.JETSTREAM

    def _wait_for_benchmark_completion(self, driver) -> float:
        """Wait for JetStream to complete and extract score.

        Args:
            driver: Selenium WebDriver instance

        Returns:
            JetStream score
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.support.ui import WebDriverWait

        # Click start button
        try:
            start_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, "button#start, a.start-button")
                )
            )
            start_button.click()
        except Exception:
            pass

        # Wait for results (JetStream typically takes 5-10 minutes)
        try:
            result_element = WebDriverWait(driver, self.timeout).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, ".score, #result-number")
                )
            )
            score_text = result_element.text
            return float(score_text.split()[0])
        except Exception as e:
            raise RuntimeError(f"Failed to get JetStream results: {e}")

    def parse_results(self, output: str) -> float:
        """Parse JetStream results.

        Args:
            output: Raw output from benchmark

        Returns:
            JetStream score
        """
        try:
            if "Score:" in output:
                score_str = output.split("Score:")[1].split()[0]
                return float(score_str)
            return 0.0
        except (IndexError, ValueError):
            return 0.0


class BasemarkRunner(BenchmarkRunner):
    """Basemark Web 3.0 benchmark runner."""

    def get_benchmark_url(self) -> str:
        """Get Basemark Web 3.0 URL."""
        return "https://web.basemark.com/"

    def get_benchmark_type(self) -> BenchmarkType:
        """Get benchmark type."""
        return BenchmarkType.BASEMARK

    def _wait_for_benchmark_completion(self, driver) -> float:
        """Wait for Basemark to complete and extract score.

        Args:
            driver: Selenium WebDriver instance

        Returns:
            Basemark score
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.support.ui import WebDriverWait

        # Click start/run button
        try:
            start_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, "button.start, #run-button")
                )
            )
            start_button.click()
        except Exception:
            pass

        # Wait for results (Basemark typically takes 3-5 minutes)
        try:
            result_element = WebDriverWait(driver, self.timeout).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, ".overall-score, #score")
                )
            )
            score_text = result_element.text
            return float(score_text.split()[0])
        except Exception as e:
            raise RuntimeError(f"Failed to get Basemark results: {e}")

    def parse_results(self, output: str) -> float:
        """Parse Basemark results.

        Args:
            output: Raw output from benchmark

        Returns:
            Basemark score
        """
        try:
            if "Overall Score:" in output:
                score_str = output.split("Overall Score:")[1].split()[0]
                return float(score_str)
            return 0.0
        except (IndexError, ValueError):
            return 0.0


def get_benchmark_runner(
    benchmark_type: BenchmarkType, browser: BrowserName, timeout: int = 300
) -> BenchmarkRunner:
    """Factory function to get appropriate benchmark runner.

    Args:
        benchmark_type: Type of benchmark to run
        browser: Browser to benchmark
        timeout: Timeout in seconds

    Returns:
        Benchmark runner instance
    """
    runners = {
        BenchmarkType.SPEEDOMETER: SpeedometerRunner,
        BenchmarkType.JETSTREAM: JetStreamRunner,
        BenchmarkType.BASEMARK: BasemarkRunner,
    }

    runner_class = runners.get(benchmark_type)
    if not runner_class:
        raise ValueError(f"Unknown benchmark type: {benchmark_type}")

    return runner_class(browser=browser, timeout=timeout)


def save_results(results: list[BenchmarkResult], output_file: Path) -> None:
    """Save benchmark results to JSON file.

    Args:
        results: List of benchmark results
        output_file: Path to output file
    """
    data = {
        "results": [r.to_dict() for r in results],
        "saved_at": datetime.now().isoformat(),
    }

    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w") as f:
        json.dump(data, f, indent=2)


def load_results(input_file: Path) -> list[BenchmarkResult]:
    """Load benchmark results from JSON file.

    Args:
        input_file: Path to input file

    Returns:
        List of benchmark results
    """
    with open(input_file, "r") as f:
        data = json.load(f)

    return [BenchmarkResult.from_dict(r) for r in data["results"]]


def compare_results(
    before_results: list[BenchmarkResult], after_results: list[BenchmarkResult]
) -> list[BenchmarkComparison]:
    """Compare before and after benchmark results.

    Args:
        before_results: Results before optimization
        after_results: Results after optimization

    Returns:
        List of comparisons
    """
    comparisons = []

    # Create lookup for after results
    after_lookup = {
        (r.benchmark, r.browser): r for r in after_results if r.error is None
    }

    # Compare matching results
    for before in before_results:
        if before.error is not None:
            continue

        key = (before.benchmark, before.browser)
        after = after_lookup.get(key)

        if after:
            comparison = BenchmarkComparison.from_results(before, after)
            comparisons.append(comparison)

    return comparisons

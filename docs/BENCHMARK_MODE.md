# Benchmark Mode

Benchmark Mode allows you to measure browser performance before and after applying optimizations, providing quantitative proof of improvements.

## Overview

The benchmark feature automates running industry-standard browser benchmarks:

- **Speedometer 3.0**: Measures responsiveness by simulating user interactions
- **JetStream 2.1**: Tests JavaScript and WebAssembly performance  
- **Basemark Web 3.0**: Comprehensive web technology benchmark

## Quick Start

### Basic Workflow

```bash
# 1. Run baseline benchmarks (before optimization)
optimize-browsers benchmark --before --browser edge --output before.json

# 2. Apply optimizations
optimize-browsers apply --profile highest_performance

# 3. Run benchmarks again (after optimization)
optimize-browsers benchmark --after --browser edge --compare before.json
```

This will automatically compare results and show improvements.

## Installation

Benchmark mode requires Selenium WebDriver:

```bash
pip install selenium
```

### WebDriver Setup

You also need browser-specific drivers:

#### Windows (using winget)

```powershell
# Edge Driver (built-in with Edge)
# Chrome Driver
winget install Google.Chrome.Driver

# Firefox GeckoDriver
winget install Mozilla.GeckoDriver
```

#### macOS (using Homebrew)

```bash
brew install chromedriver
brew install geckodriver
```

#### Linux (Ubuntu/Debian)

```bash
# Chrome Driver
sudo apt install chromium-chromedriver

# Firefox GeckoDriver  
sudo apt install firefox-geckodriver
```

## Command Reference

### Benchmark Command

```bash
optimize-browsers benchmark [OPTIONS]
```

#### Options

| Option | Description |
|--------|-------------|
| `-b, --browser TEXT` | Browser to benchmark (can specify multiple) |
| `-t, --benchmark-type TEXT` | Benchmark type: speedometer, jetstream, basemark, all |
| `--before` | Mark this as "before optimization" run |
| `--after` | Mark this as "after optimization" run |
| `--compare PATH` | Compare with results from JSON file |
| `--output PATH` | Save results to JSON file |
| `--timeout INT` | Benchmark timeout in seconds (default: 300) |

#### Examples

```bash
# Run all benchmarks on Microsoft Edge
optimize-browsers benchmark --browser edge

# Run specific benchmark only
optimize-browsers benchmark --browser chrome --benchmark-type speedometer

# Benchmark multiple browsers
optimize-browsers benchmark --browser edge --browser chrome --browser firefox

# Run with custom timeout (10 minutes)
optimize-browsers benchmark --browser edge --timeout 600

# Save results for later comparison
optimize-browsers benchmark --browser edge --output baseline.json
```

## Benchmark Types

### Speedometer 3.0

**URL**: <https://browserbench.org/Speedometer3.0/>  
**Focus**: Real-world web app responsiveness  
**Duration**: ~3 minutes  
**Score**: Runs per minute (higher is better)

Simulates user interactions with popular frameworks (React, Angular, Vue, etc.).

### JetStream 2.1

**URL**: <https://browserbench.org/JetStream2.1/>  
**Focus**: JavaScript and WebAssembly performance  
**Duration**: ~5-10 minutes  
**Score**: Composite score (higher is better)

Tests code compilation, execution, and garbage collection.

### Basemark Web 3.0

**URL**: <https://web.basemark.com/>  
**Focus**: Comprehensive web technology testing  
**Duration**: ~3-5 minutes  
**Score**: Overall score (higher is better)

Tests graphics, CSS, DOM manipulation, and more.

## Workflow Examples

### Example 1: Single Browser Before/After

```bash
# Step 1: Establish baseline
optimize-browsers benchmark \
  --browser edge \
  --benchmark-type all \
  --before \
  --output edge-before.json

# Step 2: Apply optimizations
optimize-browsers apply --profile highest_performance

# Step 3: Measure improvements
optimize-browsers benchmark \
  --browser edge \
  --benchmark-type all \
  --after \
  --compare edge-before.json \
  --output edge-after.json
```

### Example 2: Compare Multiple Profiles

```bash
# Baseline (no optimization)
optimize-browsers benchmark --browser edge --output baseline.json

# Apply balanced profile
optimize-browsers apply --profile balanced
optimize-browsers benchmark --browser edge --compare baseline.json --output balanced.json

# Apply highest_performance profile  
optimize-browsers apply --profile highest_performance
optimize-browsers benchmark --browser edge --compare baseline.json --output performance.json
```

### Example 3: Multiple Browsers

```bash
# Test all Chromium browsers
optimize-browsers benchmark \
  --browser edge \
  --browser chrome \
  --browser brave \
  --before \
  --output chromium-before.json

optimize-browsers apply --profile highest_performance

optimize-browsers benchmark \
  --browser edge \
  --browser chrome \
  --browser brave \
  --after \
  --compare chromium-before.json
```

## Understanding Results

### Output Format

Results are saved as JSON:

```json
{
  "results": [
    {
      "benchmark": "speedometer",
      "browser": "edge",
      "score": 150.5,
      "timestamp": "2026-01-01T12:00:00",
      "details": {
        "timeout": 300,
        "platform": {
          "system": "Windows",
          "release": "10",
          "machine": "AMD64"
        }
      },
      "error": null
    }
  ],
  "saved_at": "2026-01-01T12:05:00"
}
```

### Comparison Output

When using `--compare`, results are displayed in a table:

```
┌──────────┬─────────────┬────────┬────────┬─────────┬──────────┐
│ Browser  │ Benchmark   │ Before │ After  │ Change  │ % Change │
├──────────┼─────────────┼────────┼────────┼─────────┼──────────┤
│ edge     │ speedometer │ 135.2  │ 152.8  │ ↑ +17.6 │ +13.0%   │
│ edge     │ jetstream   │ 185.4  │ 201.2  │ ↑ +15.8 │ +8.5%    │
│ edge     │ basemark    │ 742.1  │ 821.5  │ ↑ +79.4 │ +10.7%   │
└──────────┴─────────────┴────────┴────────┴─────────┴──────────┘

✓ Improvements: 3/3
Average improvement: +10.7%
```

### Interpreting Scores

#### Good Improvements

- **5-10%**: Noticeable performance gain
- **10-20%**: Significant improvement
- **20%+**: Exceptional optimization

#### Regression (Negative)

- Check if other applications were running
- Verify browser was restarted after optimization
- Try running benchmark again (variance is normal)

## Troubleshooting

### WebDriver Not Found

**Error**: `selenium.common.exceptions.WebDriverException: Message: 'chromedriver' executable needs to be in PATH`

**Solution**: Install the appropriate WebDriver (see Installation section)

### Benchmark Timeout

**Error**: `RuntimeError: Failed to get Speedometer results: timeout`

**Solution**:

1. Increase timeout: `--timeout 600`
2. Close other applications
3. Disable browser extensions
4. Check internet connection

### Score Extraction Failed

**Error**: `Failed to get JetStream results: could not locate element`

**Solution**:

1. Benchmark website may have changed layout
2. Browser security settings may block automation
3. Try updating Selenium: `pip install --upgrade selenium`

### Inconsistent Results

Benchmarks can vary by 5-10% between runs due to:

- Background processes
- CPU thermal throttling
- Network conditions
- Random timing variations

**Best Practices**:

1. Close unnecessary applications
2. Run multiple times and average
3. Ensure consistent system state
4. Use AC power (not battery)

## Advanced Usage

### Custom Benchmark Scripts

You can use the benchmark module in your own scripts:

```python
from optimize_browsers.config.models import BrowserName
from optimize_browsers.core.benchmark import (
    BenchmarkType,
    get_benchmark_runner,
    compare_results,
    save_results,
    load_results,
)

# Run benchmark
runner = get_benchmark_runner(
    BenchmarkType.SPEEDOMETER,
    BrowserName.EDGE,
    timeout=300
)
result = runner.run()

print(f"Score: {result.score}")

# Save results
save_results([result], "results.json")

# Compare with previous run
before_results = load_results("before.json")
after_results = load_results("after.json")
comparisons = compare_results(before_results, after_results)

for comp in comparisons:
    print(f"{comp.browser}: {comp.improvement_percent:+.1f}%")
```

### Batch Testing

Test multiple configurations:

```bash
#!/bin/bash

profiles=("balanced" "highest_performance" "resource_min")

for profile in "${profiles[@]}"; do
    echo "Testing $profile..."
    
    optimize-browsers apply --profile "$profile"
    optimize-browsers benchmark \
        --browser edge \
        --compare baseline.json \
        --output "${profile}-results.json"
    
    sleep 60  # Cool down between tests
done
```

## Benchmark Settings by Profile

Different profiles will produce different benchmark scores:

| Profile | Expected Improvement | Trade-offs |
|---------|---------------------|------------|
| **highest_performance** | 10-20% | Higher resource usage |
| **balanced** | 5-10% | Good balance |
| **resource_min** | -5 to +5% | Lower resource usage prioritized |
| **enterprise** | 8-15% | Security + performance |
| **privacy** | 0-8% | Privacy features may impact speed |

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Browser Performance Tests

on: [push, pull_request]

jobs:
  benchmark:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      
      - name: Install dependencies
        run: |
          pip install -e .
          pip install selenium
          sudo apt install chromium-chromedriver
      
      - name: Run baseline benchmarks
        run: |
          optimize-browsers benchmark \
            --browser chromium \
            --benchmark-type speedometer \
            --output baseline.json
      
      - name: Apply optimizations
        run: |
          optimize-browsers apply --profile highest_performance
      
      - name: Run optimized benchmarks
        run: |
          optimize-browsers benchmark \
            --browser chromium \
            --benchmark-type speedometer \
            --compare baseline.json
```

## Performance Tips

### For Accurate Results

1. **System Preparation**:
   - Restart browser before each run
   - Close unnecessary applications
   - Disable antivirus scans during testing
   - Use consistent power settings

2. **Multiple Runs**:

   ```bash
   for i in {1..3}; do
       optimize-browsers benchmark --browser edge --output "run-$i.json"
   done
   ```

3. **Statistical Significance**:
   - Run at least 3 times
   - Discard outliers
   - Calculate average and standard deviation

### Benchmark-Specific Tips

**Speedometer**:

- Most consistent results
- Best for real-world performance
- Sensitive to browser extensions

**JetStream**:

- Longest runtime
- CPU-intensive
- Check for thermal throttling

**Basemark**:

- GPU-dependent
- Requires good internet connection
- May vary with graphics drivers

## See Also

- [CONFIGURATION.md](CONFIGURATION.md) - Profile configuration
- [BROWSER_OPTIMIZATIONS.md](BROWSER_OPTIMIZATIONS.md) - Optimization details
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - General troubleshooting

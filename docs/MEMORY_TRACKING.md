# Memory Usage Tracking

Track browser memory usage before and after optimizations to measure the real-world impact of your configuration changes.

## Overview

The Memory Usage Tracking feature provides quantitative analysis of how browser optimizations affect memory consumption. It captures memory snapshots, compares them, and shows the actual memory saved.

### Key Features

- **Process Detection**: Automatically finds and monitors browser processes
- **Memory Snapshots**: Captures current memory usage with timestamps
- **Before/After Comparison**: Quantifies memory savings from optimizations
- **Cross-Platform**: Works on Windows, Linux, and macOS
- **JSON Export**: Save snapshots for later comparison or reporting

## Quick Start

### Basic Workflow

1. **Take a baseline snapshot** (before optimization):

   ```bash
   optimize-browsers memory edge --before -o before.json
   ```

2. **Apply optimizations**:

   ```bash
   optimize-browsers apply --profile resource_min
   ```

3. **Take an after snapshot and compare**:

   ```bash
   optimize-browsers memory edge --after --compare before.json -o after.json
   ```

### Example Output

```
╭─────────────────── Memory Usage Comparison ───────────────────╮
│ Metric          │ Before  │ After   │ Change        │
├─────────────────┼─────────┼─────────┼───────────────┤
│ Total Memory    │ 1.2 GB  │ 956 MB  │ ↑ 268 MB      │
│ Avg per Process │ 401 MB  │ 319 MB  │ +20.5%        │
│ Processes       │ 3       │ 3       │ 0             │
╰─────────────────────────────────────────────────────────────────╯

✓ Memory saved: 268 MB (22.3%)
```

## Supported Browsers

Memory tracking supports all browsers:

- Microsoft Edge
- Google Chrome
- Mozilla Firefox
- Brave
- Opera / Opera GX
- Vivaldi
- Arc
- Waterfox
- Chromium

## CLI Command

### `optimize-browsers memory`

Track memory usage for a specific browser.

#### Arguments

- `BROWSER`: Browser to track (edge, chrome, firefox, brave, etc.)

#### Options

- `--before`: Take a 'before' snapshot (baseline before optimization)
- `--after`: Take an 'after' snapshot (after applying optimizations)
- `--compare PATH`: Compare with a previous snapshot file
- `--output PATH` / `-o PATH`: Save snapshot to JSON file

#### Examples

```bash
# Take baseline snapshot
optimize-browsers memory chrome --before -o baseline.json

# Take snapshot and compare with baseline
optimize-browsers memory chrome --compare baseline.json

# Full workflow: before, optimize, after
optimize-browsers memory edge --before -o before.json
optimize-browsers apply --profile highest_performance
optimize-browsers memory edge --after --compare before.json -o after.json

# Track multiple browsers
optimize-browsers memory firefox --before -o firefox-before.json
optimize-browsers memory chrome --before -o chrome-before.json
optimize-browsers apply --profile balanced
optimize-browsers memory firefox --compare firefox-before.json
optimize-browsers memory chrome --compare chrome-before.json
```

## Snapshot Data

### Snapshot Format

Each snapshot captures:

```json
{
  "snapshots": [
    {
      "browser": "edge",
      "timestamp": "2026-01-01T10:30:00.123456",
      "process_count": 3,
      "total_memory_mb": 1248.5,
      "average_memory_per_process_mb": 416.17,
      "details": {
        "process_ids": [1234, 5678, 9012],
        "system_memory_total_mb": 16384.0,
        "system_memory_available_mb": 8192.0,
        "system_memory_percent": 50.0
      }
    }
  ],
  "saved_at": "2026-01-01T10:30:00.123456"
}
```

### Snapshot Details

- **browser**: Which browser was monitored
- **timestamp**: When the snapshot was taken
- **process_count**: Number of browser processes running
- **total_memory_mb**: Total memory used by all browser processes
- **average_memory_per_process_mb**: Average memory per process
- **details**: Additional system information
  - **process_ids**: PIDs of browser processes
  - **system_memory_total_mb**: Total system RAM
  - **system_memory_available_mb**: Available system RAM
  - **system_memory_percent**: System RAM usage percentage

## Comparison Metrics

When comparing before/after snapshots, you get:

### Memory Saved

- **Absolute**: Memory reduction in MB or GB
- **Percentage**: Memory reduction as a percentage

### Process Count Change

- Shows if optimization changed the number of browser processes
- Can indicate process pooling or isolation changes

### Example Comparison

```
Memory Snapshot: edge
┌───────────────────┬──────────────┐
│ Metric            │ Value        │
├───────────────────┼──────────────┤
│ Processes         │ 8            │
│ Total Memory      │ 2.1 GB       │
│ Avg per Process   │ 268 MB       │
│ Timestamp         │ 10:45:32     │
└───────────────────┴──────────────┘

Comparing with previous snapshot...

Memory Usage Comparison
┌──────────────────┬─────────┬─────────┬──────────────┐
│ Metric           │ Before  │ After   │ Change       │
├──────────────────┼─────────┼─────────┼──────────────┤
│ Total Memory     │ 2.5 GB  │ 2.1 GB  │ ↑ 410 MB     │
│ Avg per Process  │ 312 MB  │ 268 MB  │ +14.1%       │
│ Processes        │ 8       │ 8       │ 0            │
└──────────────────┴─────────┴─────────┴──────────────┘

✓ Memory saved: 410 MB (16.4%)
```

## Integration with Profiles

### Profile-Specific Memory Impact

Different optimization profiles have different memory impacts:

#### `highest_performance`

- **Expected**: Slight memory increase (2-5%)
- **Reason**: Hardware acceleration, preloading, aggressive caching
- **Trade-off**: Better performance for more memory

#### `balanced`

- **Expected**: Neutral to slight reduction (0-5%)
- **Reason**: Balanced settings, moderate caching
- **Trade-off**: Good performance with reasonable memory

#### `resource_min`

- **Expected**: Significant reduction (15-30%)
- **Reason**: Disabled acceleration, tab sleeping, minimal caching
- **Trade-off**: Lower performance for memory savings

### Testing Profile Impact

```bash
# Test resource_min profile
optimize-browsers memory edge --before -o resource-min-before.json
optimize-browsers apply --profile resource_min
optimize-browsers memory edge --compare resource-min-before.json

# Test highest_performance profile  
optimize-browsers memory edge --before -o performance-before.json
optimize-browsers apply --profile highest_performance
optimize-browsers memory edge --compare performance-before.json

# Compare profiles
# (Review the saved JSON files to see which profile works best for your use case)
```

## Use Cases

### 1. Optimize for Low-Memory Systems

**Goal**: Reduce browser memory usage on systems with limited RAM

```bash
# Baseline
optimize-browsers memory chrome --before -o baseline.json

# Try resource_min profile
optimize-browsers apply --profile resource_min
optimize-browsers memory chrome --compare baseline.json -o resource-min.json

# Check savings
# If savings are significant (>20%), keep the profile
# Otherwise, try balanced profile
```

### 2. Performance vs Memory Trade-Off Analysis

**Goal**: Find the sweet spot between performance and memory

```bash
# Test each profile and save results
for profile in highest_performance balanced resource_min; do
  optimize-browsers apply --profile $profile
  optimize-browsers memory edge --after -o "memory-$profile.json"
  optimize-browsers benchmark edge --quick -o "benchmark-$profile.json"
done

# Compare memory and performance results to choose optimal profile
```

### 3. Multi-Browser Memory Analysis

**Goal**: Compare memory usage across different browsers

```bash
# Snapshot all browsers
for browser in edge chrome firefox brave; do
  optimize-browsers memory $browser -o "$browser-memory.json"
done

# Review JSON files to see which browser is most memory-efficient
```

### 4. Enterprise Deployment Validation

**Goal**: Verify memory improvements before rolling out to all machines

```bash
# Before deployment
optimize-browsers memory edge --before -o pre-deployment.json

# Apply enterprise profile
optimize-browsers apply --config config/enterprise.yaml

# After deployment
optimize-browsers memory edge --compare pre-deployment.json -o post-deployment.json

# If memory savings meet requirements, deploy to all machines
```

## Troubleshooting

### "Browser is not running"

**Cause**: The browser has no running processes

**Solution**:

1. Start the browser before taking a snapshot
2. Ensure the browser is actively running (not just closed with background tasks)
3. Check that the browser is installed correctly

### "Permission denied"

**Cause**: Cannot access process memory information

**Solution**:

- On Windows: May need admin privileges for some browsers
- On Linux: Check `/proc` access permissions
- On macOS: Grant Terminal appropriate permissions in System Preferences

### Inconsistent Results

**Cause**: Browser behavior varies based on usage

**Solution**:

1. Take snapshots with similar browser states (same tabs open)
2. Wait a few minutes after applying optimizations before taking "after" snapshot
3. Close and restart browser between profile changes
4. Take multiple snapshots and average results

### Memory Increases After Optimization

**Possible Reasons**:

- `highest_performance` profile increases memory for better performance
- More tabs/extensions were opened in "after" snapshot
- Browser updated between snapshots
- System caching effects

**Diagnosis**:

```bash
# Check process details in saved JSON files
cat before.json | grep -A 5 "details"
cat after.json | grep -A 5 "details"

# Ensure same browser state and retry
```

## Technical Details

### Process Detection

The tool uses `psutil` to enumerate running processes and match them against known browser process names:

- **Windows**: `msedge.exe`, `chrome.exe`, `firefox.exe`, etc.
- **Linux**: `msedge`, `chrome`, `firefox`, `google-chrome`, etc.
- **macOS**: Same as Linux, plus `Arc` (capitalized)

### Memory Calculation

- **RSS (Resident Set Size)**: Physical memory actually used by the process
- **Total Memory**: Sum of RSS for all browser processes
- **Average Memory**: Total divided by process count
- **System Memory**: Captured using `psutil.virtual_memory()`

### Accuracy

- **Precision**: Memory values rounded to 2 decimal places (MB)
- **Consistency**: Multiple processes for the same browser are aggregated
- **Real-Time**: Snapshots capture instantaneous memory usage
- **System-Wide**: Includes all browser processes (main, GPU, renderer, extensions)

## Best Practices

### 1. Consistent Test Conditions

- Use the same tabs and extensions in before/after tests
- Wait 2-3 minutes after starting browser before taking snapshot
- Close other applications to reduce system memory pressure

### 2. Multiple Snapshots

Take 3 snapshots and average:

```bash
# Take 3 baselines
for i in 1 2 3; do
  optimize-browsers memory edge -o baseline-$i.json
  sleep 30
done

# Average the results manually or via script
```

### 3. Browser Restart

Always restart the browser between profile changes:

```bash
# 1. Take baseline
optimize-browsers memory chrome --before -o before.json

# 2. Close Chrome completely

# 3. Apply optimization
optimize-browsers apply --profile balanced

# 4. Start Chrome with same tabs

# 5. Wait 2-3 minutes for stabilization

# 6. Take after snapshot
optimize-browsers memory chrome --compare before.json -o after.json
```

### 4. Documentation

Document your findings:

```bash
# Create a report
echo "Memory Test Results" > memory-report.md
echo "==================" >> memory-report.md
echo "" >> memory-report.md
optimize-browsers memory edge --compare baseline.json | tee -a memory-report.md
```

## Related Features

- **[Benchmark Mode](BENCHMARK_MODE.md)**: Measure performance impact alongside memory usage
- **[Configuration Profiles](CONFIGURATION.md)**: Learn about different optimization profiles
- **[Status Command](QUICK_START.md#checking-current-status)**: View current optimization status

## Dependencies

Memory tracking requires:

- **psutil**: Cross-platform process utilities (`pip install psutil`)

## FAQ

### Q: How often should I take memory snapshots?

**A**: Take snapshots:

- Before/after each optimization profile change
- Monthly to monitor long-term trends
- After browser updates
- When experiencing performance issues

### Q: Can I compare snapshots from different browsers?

**A**: No, comparisons only work between snapshots of the same browser. However, you can manually review JSON files to compare different browsers.

### Q: Do extensions affect memory usage?

**A**: Yes, extensions significantly impact memory. Disable unnecessary extensions before testing for accurate baseline measurements.

### Q: How does memory tracking differ from benchmark mode?

**A**:

- **Memory Tracking**: Measures RAM usage (quantitative resource consumption)
- **Benchmark Mode**: Measures performance/speed (qualitative execution speed)
- **Both Together**: Provides complete picture of optimization impact

### Q: Can I automate memory testing?

**A**: Yes! Use shell scripts:

```bash
#!/bin/bash
# automated-memory-test.sh

BROWSER="edge"
PROFILE="balanced"

# Baseline
optimize-browsers memory $BROWSER --before -o baseline.json

# Apply profile
optimize-browsers apply --profile $PROFILE

# Wait for stabilization
sleep 60

# Compare
optimize-browsers memory $BROWSER --compare baseline.json -o results.json

echo "Test complete. Results saved to results.json"
```

## See Also

- [Benchmark Mode Documentation](BENCHMARK_MODE.md)
- [Configuration Guide](CONFIGURATION.md)
- [Troubleshooting Guide](TROUBLESHOOTING.md)
- [Quick Start Guide](QUICK_START.md)

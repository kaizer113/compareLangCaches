# LangCache Comparison Tool

A comprehensive tool for comparing different LangCache configurations by populating and searching multiple cache instances with the same dataset.

## 🎯 Purpose

Compare the performance and accuracy of different LangCache configurations:
- **Different indexing strategies** (FLAT vs HNSW)
- **Different HNSW tuning parameters** (ef_construction, M, ef_runtime)
- **Different embedding models**
- **Different similarity thresholds**

## 📋 Features

- ✅ **Multi-threaded processing** for high performance
- ✅ **Batch processing** for efficient API usage
- ✅ **Automatic retry logic** for resilient connections
- ✅ **Comprehensive statistics** (hit ratios, distance metrics)
- ✅ **CSV output** for easy analysis in Excel/Google Sheets
- ✅ **Configurable similarity thresholds** for testing multiple values
- ✅ **Resume capability** with skip options
- ✅ **Debug mode** for troubleshooting

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.7 or higher
- LangCache service credentials
- CSV file with transcription data

### 2. Installation

```bash
# Install required packages
pip install -r requirements.txt
```

### 3. Configuration

1. **Edit `config.py`** with your LangCache credentials:
```python
LANGCACHE_SERVER_URL = "https://your-langcache-server.com"

LANGCACHE_SERVICES = {
    "service1": {
        "name": "FLAT Index",
        "cache_id": "your-cache-id",
        "api_key": "your-api-key"
    },
    "service2": {
        "name": "HNSW Index",
        "cache_id": "your-cache-id",
        "api_key": "your-api-key"
    }
}
```

2. **Prepare your data file** (`transcriptions_uniques.csv`):
```csv
transcription
your first text entry
your second text entry
your third text entry
```

### 4. Run the Tool

```bash
python compareLangCaches.py
```

## 📊 How It Works

### Phase 1: Population (Optional)
- Loads unique entries from CSV file
- Writes each entry to all configured cache services
- Uses multi-threading for parallel writes
- Can be skipped if caches are already populated

### Phase 2: Search & Compare
- Searches each entry in all cache services
- Records the 2nd-best match (1st is typically exact match)
- Compares results across different cache configurations
- Generates detailed CSV reports

### Phase 3: Analysis
- Calculates hit ratios for each cache
- Computes distance statistics (mean, median)
- Identifies entries with different results across caches
- Outputs summary statistics

## 📁 Output Files

### Detailed Match Results
`output_matches{threshold}.csv` - One file per similarity threshold
```csv
Original Entry,Cache1 Match,Cache1 Distance,Cache2 Match,Cache2 Distance,...,Different
"example text","similar text",0.85,"another text",0.82,...,YES
```

### Summary Statistics
`output_matches.csv` - Aggregated statistics across all thresholds
```csv
Threshold,Cache1 Hits,Cache1 Misses,Cache1 Hit Ratio,Cache1 Avg Distance,...
0.91,850,150,85.0%,0.8234,...
0.92,820,180,82.0%,0.8156,...
```

### Example Output Files
The package includes example output files to show the expected format:
- `output_matches.example.csv` - Example summary statistics
- `output_matches0.91.example.csv` - Example detailed results at 0.91 threshold
- `output_matches0.92.example.csv` - Example detailed results at 0.92 threshold
- `output_matches0.93.example.csv` - Example detailed results at 0.93 threshold

These files show what your actual output will look like after running the tool.

## ⚙️ Configuration Options

Edit the configuration section in `compareLangCaches.py`:

```python
# Similarity threshold range (in percentage)
SIMILARITY_THRESHOLD_start = 91  # 0.91
SIMILARITY_THRESHOLD_end = 94    # 0.94 (exclusive)

# Processing configuration
NUM_THREADS = 50          # Parallel threads
BATCH_SIZE = 200          # Entries per batch
SKIP_POPULATION = True    # Skip Phase 1 if caches populated
MAX_ENTRIES = 10000       # Limit entries (None = all)
SKIP_FIRST_N_ENTRIES = 0  # Skip first N entries
DEBUG_TRACE = False       # Enable verbose logging
```

## 📈 Performance Tips

1. **Adjust thread count** based on your API rate limits
2. **Increase batch size** for better throughput (more memory usage)
3. **Use SKIP_POPULATION** to avoid re-populating caches
4. **Test with MAX_ENTRIES** before running full dataset
5. **Monitor API rate limits** and adjust accordingly

## 🔍 Understanding the Results

### Hit Ratio
Percentage of queries that found a 2nd match above the similarity threshold.
- **Higher is better** for recall
- Compare across different cache configurations

### Distance Metrics
- **Average Distance**: Mean similarity score of all matches
- **Median Distance**: Middle value of similarity scores
- **Lower distances** = more similar matches

### Different Results
Entries where different caches returned different 2nd-best matches.
- Indicates configuration sensitivity
- Useful for understanding trade-offs

## 🛠️ Troubleshooting

### Connection Errors
- Verify `LANGCACHE_SERVER_URL` in config.py
- Check cache_id and api_key credentials
- Ensure network connectivity

### Performance Issues
- Reduce `NUM_THREADS` if hitting rate limits
- Decrease `BATCH_SIZE` if memory constrained
- Enable `DEBUG_TRACE` to identify bottlenecks

### No Matches Found
- Lower `SIMILARITY_THRESHOLD_start` value
- Verify caches are populated (set `SKIP_POPULATION = False`)
- Check that data was written successfully in Phase 1

## 📝 Example Use Cases

### Compare FLAT vs HNSW
```python
LANGCACHE_SERVICES = {
    "flat": {"name": "FLAT", ...},
    "hnsw": {"name": "HNSW", ...}
}
```

### Test Different Thresholds
```python
SIMILARITY_THRESHOLD_start = 85
SIMILARITY_THRESHOLD_end = 95
# Tests: 0.85, 0.86, 0.87, ..., 0.94
```

### Quick Test Run
```python
MAX_ENTRIES = 100
DEBUG_TRACE = True
```

## 📄 License

MIT License - Feel free to use and modify for your needs.

## 👥 Contributing

This tool is maintained by the Redis team. Contributions and feedback welcome!

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the configuration options
3. Enable DEBUG_TRACE for detailed logs
4. Contact your team's LangCache administrator


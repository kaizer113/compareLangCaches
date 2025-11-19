# Quick Start Guide

Get up and running with the LangCache Comparison Tool in 5 minutes!

## ⚡ 5-Minute Setup

### 1. Install Dependencies (1 min)
```bash
pip install -r requirements.txt
```

### 2. Configure Services (2 min)
```bash
# Copy example config
cp config.example.py config.py

# Edit config.py with your credentials
# Replace: LANGCACHE_SERVER_URL, cache_id, api_key
```

### 3. Prepare Data (1 min)
```bash
# Option A: Use your data
# Make sure transcriptions_uniques.csv exists with format:
# transcription
# your text here
# more text here

# Option B: Use example data
cp transcriptions_uniques.example.csv transcriptions_uniques.csv
```

### 4. Run Tool (1 min)
```bash
python compareLangCaches.py
```

## 🎯 Common Use Cases

### Test with Small Dataset
```python
# Edit compareLangCaches.py:
MAX_ENTRIES = 100
SKIP_POPULATION = False
```

### Compare Two Caches
```python
# Edit config.py:
LANGCACHE_SERVICES = {
    "cache1": {"name": "FLAT", "cache_id": "...", "api_key": "..."},
    "cache2": {"name": "HNSW", "cache_id": "...", "api_key": "..."}
}
```

### Test Multiple Thresholds
```python
# Edit compareLangCaches.py:
SIMILARITY_THRESHOLD_start = 85  # 0.85
SIMILARITY_THRESHOLD_end = 95    # 0.95 (exclusive)
```

### Skip Population (Faster)
```python
# Edit compareLangCaches.py:
SKIP_POPULATION = True  # If caches already populated
```

## 📊 Understanding Output

### Summary File: `output_matches.csv`
| Threshold | Cache1 Hits | Cache1 Hit Ratio | Cache1 Avg Distance |
|-----------|-------------|------------------|---------------------|
| 0.91      | 850         | 85.0%            | 0.8234              |
| 0.92      | 820         | 82.0%            | 0.8156              |

**What it means:**
- **Hit Ratio**: % of queries that found a 2nd match
- **Avg Distance**: Mean similarity score (lower = more similar)

### Detailed Files: `output_matches{threshold}.csv`
| Original Entry | Cache1 Match | Cache1 Distance | Different |
|----------------|--------------|-----------------|-----------|
| "example text" | "similar"    | 0.85            | NO        |

**What it means:**
- **Original Entry**: Your search query
- **Cache Match**: 2nd-best match found
- **Distance**: Similarity score
- **Different**: YES if caches returned different matches

## 🔧 Quick Troubleshooting

### Connection Failed
```
❌ Service connection failed
```
**Fix:** Check `LANGCACHE_SERVER_URL` in config.py

### No Matches Found
```
Hit Ratio: 0.00%
```
**Fix:** Lower `SIMILARITY_THRESHOLD_start` or populate caches

### File Not Found
```
❌ transcriptions_uniques.csv file not found
```
**Fix:** Create CSV file or use example: `cp transcriptions_uniques.example.csv transcriptions_uniques.csv`

### Import Error
```
ModuleNotFoundError: No module named 'langcache'
```
**Fix:** Run `pip install -r requirements.txt`

## 📚 Next Steps

1. ✅ Run with example data to verify setup
2. ✅ Review output CSV files
3. ✅ Configure with your actual services
4. ✅ Run with your data
5. ✅ Analyze results

## 🆘 Need Help?

- 📖 Full documentation: [README.md](README.md)
- 🔧 Detailed setup: [SETUP.md](SETUP.md)
- 🐛 Enable debug: `DEBUG_TRACE = True`
- 💬 Contact: Your LangCache administrator

## 🎉 You're Ready!

That's it! You're now ready to compare LangCache configurations.

**Pro Tips:**
- Start with `MAX_ENTRIES = 100` for testing
- Use `SKIP_POPULATION = True` after first run
- Compare 2-3 caches for clearest insights
- Lower thresholds = more matches (but less similar)

Happy comparing! 🚀


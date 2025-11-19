# LangCache Comparison Tool - Package Summary

## 📦 Package Contents

This package contains everything needed to compare different LangCache configurations.

### Core Files

| File | Purpose | Required |
|------|---------|----------|
| `compareLangCaches.py` | Main script | ✅ Yes |
| `config.py` | Your configuration (create from example) | ✅ Yes |
| `transcriptions_uniques.csv` | Your data (create from example) | ✅ Yes |
| `requirements.txt` | Python dependencies | ✅ Yes |

### Documentation Files

| File | Purpose | Audience |
|------|---------|----------|
| `README.md` | Complete documentation | Everyone |
| `SETUP.md` | Step-by-step setup guide | New users |
| `QUICK_START.md` | 5-minute quick start | Experienced users |
| `CHANGELOG.md` | Version history | Maintainers |

### Example/Template Files

| File | Purpose | Usage |
|------|---------|-------|
| `config.example.py` | Configuration template | Copy to config.py |
| `transcriptions_uniques.example.csv` | Sample data | Copy to transcriptions_uniques.csv |
| `output_matches.example.csv` | Example summary output | Reference for expected format |
| `output_matches*.example.csv` | Example detailed outputs | Reference for expected format |

### Supporting Files

| File | Purpose |
|------|---------|
| `.gitignore` | Git ignore rules |
| `PACKAGE_SUMMARY.md` | This file |

## 🎯 What This Tool Does

### Primary Function
Compares multiple LangCache configurations by:
1. Populating caches with the same dataset
2. Searching each entry across all caches
3. Recording and comparing the 2nd-best matches
4. Generating statistical analysis reports

### Key Capabilities
- ✅ Multi-cache comparison (2+ caches)
- ✅ Multiple similarity threshold testing
- ✅ Parallel processing for performance
- ✅ Comprehensive statistics and reports
- ✅ CSV output for easy analysis

## 👥 For Teammates

### What You Need to Provide

1. **LangCache Credentials**
   - Server URL
   - Cache IDs (one per configuration to compare)
   - API keys (one per cache)
   - Get these from your LangCache administrator

2. **Data File**
   - CSV file with transcription data
   - Format: One column named "transcription"
   - UTF-8 encoding
   - Can use example file for testing

### What's Already Configured

- ✅ Multi-threading setup (50 threads)
- ✅ Batch processing (200 per batch)
- ✅ Retry logic for resilience
- ✅ Output file naming
- ✅ Statistical calculations
- ✅ Error handling

### What You Can Customize

Edit `compareLangCaches.py` configuration section:
- Number of threads
- Batch size
- Similarity threshold range
- Entry limits (for testing)
- Debug mode

## 📊 Expected Outputs

### Files Generated

1. **output_matches.csv**
   - Summary statistics across all thresholds
   - Hit ratios, average distances, median distances
   - One row per threshold tested

2. **output_matches{threshold}.csv**
   - Detailed match results
   - One file per similarity threshold
   - Shows original entry, matches from each cache, distances

### Typical Results

For a well-configured comparison:
- Hit ratios: 70-95% (depends on threshold)
- Distance values: 0.7-0.95 (lower = more similar)
- Different results: 10-30% (varies by configuration)

## 🔄 Typical Workflow

### First Time Setup (15 minutes)
1. Install dependencies
2. Configure services in config.py
3. Prepare data file
4. Run test with MAX_ENTRIES = 100
5. Verify results

### Regular Usage (5 minutes)
1. Update data file if needed
2. Adjust configuration if needed
3. Run: `python compareLangCaches.py`
4. Review output CSV files

### Analysis (varies)
1. Open CSV files in Excel/Sheets
2. Compare hit ratios across caches
3. Analyze distance distributions
4. Identify configuration trade-offs

## 🎓 Learning Resources

### For New Users
1. Start with `QUICK_START.md` (5 min read)
2. Follow `SETUP.md` step-by-step (15 min)
3. Run with example data (5 min)
4. Review `README.md` for details (20 min)

### For Experienced Users
1. Copy config.example.py to config.py
2. Update credentials
3. Run tool
4. Refer to README.md as needed

## 🔒 Security Notes

### Sensitive Information
- `config.py` contains API keys - **DO NOT commit to git**
- `.gitignore` is configured to exclude config.py
- Use config.example.py as template only

### Best Practices
1. Keep credentials secure
2. Don't share config.py
3. Use environment variables for CI/CD
4. Rotate API keys periodically

## 🐛 Common Issues & Solutions

### Issue: Connection Failed
**Solution:** Verify LANGCACHE_SERVER_URL and credentials

### Issue: No Matches Found
**Solution:** Lower similarity threshold or populate caches

### Issue: Slow Performance
**Solution:** Reduce NUM_THREADS or increase BATCH_SIZE

### Issue: Out of Memory
**Solution:** Reduce BATCH_SIZE or MAX_ENTRIES

## 📈 Performance Expectations

### Typical Throughput
- Population: 40-60 entries/second
- Search: 30-50 entries/second
- Varies by: network speed, API limits, thread count

### Resource Usage
- CPU: Moderate (multi-threaded)
- Memory: Low-Moderate (depends on batch size)
- Network: Moderate (API calls)

## 🤝 Sharing This Package

### What to Share
- ✅ All .py files (except config.py with real credentials)
- ✅ All .md documentation files
- ✅ requirements.txt
- ✅ .gitignore
- ✅ Example files (.example.py, .example.csv)
- ✅ Example output files (output_matches*.example.csv) - shows expected format

### What NOT to Share
- ❌ config.py with real credentials
- ❌ transcriptions_uniques.csv with sensitive data (if it contains sensitive data)
- ❌ Newly generated output_matches*.csv files (keep the .example.csv versions)
- ❌ __pycache__ or other generated files

### How to Share
1. **Via Git Repository** (recommended)
   - Clone/fork repository
   - Teammates clone and configure

2. **Via ZIP File**
   - Exclude config.py and output files
   - Include all documentation
   - Include example files

## 📞 Support

### Self-Service
1. Check documentation (README.md, SETUP.md)
2. Review troubleshooting sections
3. Enable DEBUG_TRACE for detailed logs

### Team Support
1. Contact LangCache administrator for credentials
2. Contact tool maintainer for tool issues
3. Share error logs and configuration (without credentials)

## ✅ Quality Checklist

Before sharing with teammates, verify:
- [ ] All documentation files present
- [ ] Example files included
- [ ] requirements.txt up to date
- [ ] .gitignore configured
- [ ] No sensitive data in files
- [ ] Code is well-commented
- [ ] Configuration examples are clear

## 🎉 Ready to Share!

This package is production-ready and teammate-friendly. All necessary documentation, examples, and configuration templates are included.

**Next Steps:**
1. Review this summary
2. Test the tool yourself
3. Share with teammates
4. Provide support as needed

Happy sharing! 🚀


# Setup Guide - LangCache Comparison Tool

Complete step-by-step instructions for setting up and running the LangCache Comparison Tool.

## 📋 Prerequisites Checklist

Before you begin, ensure you have:

- [ ] Python 3.7 or higher installed
- [ ] Access to LangCache services (server URL, cache IDs, API keys)
- [ ] CSV file with transcription data (or sample data for testing)
- [ ] Terminal/command line access
- [ ] Text editor for configuration

## 🔧 Step 1: Get the Tool

### Option A: Clone from Repository
```bash
git clone <repository-url>
cd compareLangCaches
```

### Option B: Download as ZIP
1. Download the ZIP file
2. Extract to a folder
3. Open terminal in that folder

## 📦 Step 2: Install Dependencies

### Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### Install Required Packages
```bash
pip install -r requirements.txt
```

Expected output:
```
Successfully installed langcache-0.9.0 httpx-0.24.0 httpx-retries-0.1.0
```

## ⚙️ Step 3: Configure Your Services

### 3.1 Create Configuration File
```bash
# Copy the example config
cp config.example.py config.py
```

### 3.2 Edit config.py

Open `config.py` in your text editor and update:

#### A. LangCache Server URL
```python
LANGCACHE_SERVER_URL = "https://your-actual-server.com"
```

#### B. Cache Services
Replace the example values with your actual credentials:

```python
LANGCACHE_SERVICES = {
    "service1": {
        "name": "Your First Cache",
        "cache_id": "actual-cache-id-from-admin",
        "api_key": "actual-api-key-from-admin"
    },
    "service2": {
        "name": "Your Second Cache",
        "cache_id": "actual-cache-id-from-admin",
        "api_key": "actual-api-key-from-admin"
    }
}
```

**Where to get credentials:**
- Contact your LangCache administrator
- Check your team's credential management system
- Refer to your LangCache service documentation

### 3.3 Verify Configuration
```bash
# Test that config loads without errors
python3 -c "import config; print('✅ Config loaded successfully')"
```

## 📊 Step 4: Prepare Your Data

### Option A: Use Your Own Data

Create `transcriptions_uniques.csv` with this format:
```csv
transcription
your first text entry
your second text entry
your third text entry
```

**Requirements:**
- First row must be header: `transcription`
- One text entry per row
- UTF-8 encoding
- No empty rows

### Option B: Use Sample Data

For testing, create a small sample file:
```bash
cat > transcriptions_uniques.csv << EOF
transcription
the great warning
all the times and paw patrol sky was speechless
whole family gets arrested
hot trick shows' host on thunder
gentle bravo movies
EOF
```

## 🎯 Step 5: Configure Run Parameters

Edit `compareLangCaches.py` configuration section (around line 77):

### For First Test Run (Recommended)
```python
SKIP_POPULATION = False  # Populate caches first
MAX_ENTRIES = 100        # Test with 100 entries
DEBUG_TRACE = False      # Keep logging clean
```

### For Production Run
```python
SKIP_POPULATION = True   # Skip if already populated
MAX_ENTRIES = None       # Process all entries
DEBUG_TRACE = False      # Keep logging clean
```

## 🚀 Step 6: Run the Tool

### First Run (Population + Search)
```bash
python compareLangCaches.py
```

Expected output:
```
🚀 LangCache Population and Comparison Script
======================================================================

🔄 Connecting to LangCache services...
   ✅ Service 1 connected successfully
   ✅ Service 2 connected successfully

🔄 Loading unique transcriptions from transcriptions_uniques.csv...
✅ Loaded 100 unique transcriptions

🚀 PHASE 1: Populating all caches...
📊 Batch 1/1 complete | Total: 100 | Rate: 45.2 entries/sec

🚀 PHASE 2: Searching entries in all caches...
📊 Batch 1/1 complete | Total: 100 | Rate: 38.5 entries/sec

✅ Phase 2 complete in 2.60s
   • Service1 hits: 85 / misses: 15 (Hit Ratio: 85.00%)
   • Service2 hits: 82 / misses: 18 (Hit Ratio: 82.00%)
```

### Subsequent Runs (Search Only)
```bash
# Edit config to skip population
# Set SKIP_POPULATION = True in compareLangCaches.py
python compareLangCaches.py
```

## 📈 Step 7: Review Results

### Output Files Created

1. **output_matches{threshold}.csv** - Detailed results per threshold
   - Location: Same folder as script
   - One file per similarity threshold tested
   - Example: `output_matches0.91.csv`, `output_matches0.92.csv`

2. **output_matches.csv** - Summary statistics
   - Location: Same folder as script
   - Aggregated stats across all thresholds

### Example Output Files (Reference)

The package includes example output files so you can see the expected format before running:
- `output_matches.example.csv` - Shows summary statistics format
- `output_matches0.91.example.csv` - Shows detailed results format
- `output_matches0.92.example.csv` - Shows detailed results format
- `output_matches0.93.example.csv` - Shows detailed results format

**Tip:** Open these example files first to understand what your results will look like!

### Open in Excel/Google Sheets
```bash
# View example files first
open output_matches.example.csv

# Then view your actual results
open output_matches.csv

# macOS
open output_matches.csv

# Linux
xdg-open output_matches.csv

# Windows
start output_matches.csv
```

## ✅ Verification Checklist

After running, verify:

- [ ] No connection errors in console output
- [ ] Phase 1 completed (if not skipped)
- [ ] Phase 2 completed successfully
- [ ] Output CSV files created
- [ ] Hit ratios seem reasonable (>0%)
- [ ] Distance values are between 0 and 1

## 🔍 Troubleshooting

### "Connection failed" Error
```
❌ Service1 connection failed: Connection refused
```
**Solution:** Check LANGCACHE_SERVER_URL in config.py

### "File not found" Error
```
❌ transcriptions_uniques.csv file not found
```
**Solution:** Create the CSV file in the same folder as the script

### "Import Error" for langcache
```
ModuleNotFoundError: No module named 'langcache'
```
**Solution:** Run `pip install -r requirements.txt`

### Low Hit Ratios (0% or very low)
**Possible causes:**
- Similarity threshold too high (try lowering SIMILARITY_THRESHOLD_start)
- Caches not populated (set SKIP_POPULATION = False)
- Different data in caches vs search queries

### Script Runs Slowly
**Solutions:**
- Reduce NUM_THREADS if hitting rate limits
- Increase BATCH_SIZE for better throughput
- Use MAX_ENTRIES to test with smaller dataset first

## 🎓 Next Steps

Once setup is complete:

1. **Run a test** with MAX_ENTRIES = 100
2. **Review results** to understand output format
3. **Adjust parameters** based on your needs
4. **Run full dataset** with MAX_ENTRIES = None
5. **Analyze results** to compare cache configurations

## 📞 Getting Help

If you encounter issues:

1. Check this SETUP.md guide
2. Review README.md for configuration options
3. Enable DEBUG_TRACE = True for detailed logs
4. Contact your team's LangCache administrator
5. Check with the tool maintainer

## 🎉 Success!

You're now ready to compare LangCache configurations! 

Happy analyzing! 🚀


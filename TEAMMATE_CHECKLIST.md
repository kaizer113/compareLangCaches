# Teammate Setup Checklist

Use this checklist to ensure you have everything configured correctly.

## ✅ Pre-Setup Checklist

Before you begin, make sure you have:

- [ ] Python 3.7+ installed (`python3 --version`)
- [ ] Access to LangCache services
- [ ] LangCache server URL
- [ ] Cache IDs for services to compare
- [ ] API keys for each cache
- [ ] CSV data file (or will use example)
- [ ] Text editor for configuration
- [ ] Terminal/command line access

## ✅ Installation Checklist

### Step 1: Get the Tool
- [ ] Downloaded/cloned the tool package
- [ ] Extracted to a working directory
- [ ] Opened terminal in that directory

### Step 2: Install Dependencies
- [ ] Created virtual environment (optional but recommended)
- [ ] Activated virtual environment
- [ ] Ran `pip install -r requirements.txt`
- [ ] Verified installation succeeded (no errors)

### Step 3: Configure Services
- [ ] Copied `config.example.py` to `config.py`
- [ ] Updated `LANGCACHE_SERVER_URL` with actual server
- [ ] Added cache service configurations
- [ ] Verified each service has: name, cache_id, api_key
- [ ] Saved config.py
- [ ] Tested config loads: `python3 -c "import config; print('OK')"`

### Step 4: Prepare Data
- [ ] Created or copied `transcriptions_uniques.csv`
- [ ] Verified CSV has header row: `transcription`
- [ ] Verified CSV has data rows
- [ ] Checked file encoding is UTF-8
- [ ] Verified no empty rows

### Step 5: Configure Run Parameters
- [ ] Opened `compareLangCaches.py`
- [ ] Set `SKIP_POPULATION = False` for first run
- [ ] Set `MAX_ENTRIES = 100` for testing
- [ ] Set `DEBUG_TRACE = False` (unless debugging)
- [ ] Saved changes

## ✅ First Run Checklist

### Before Running
- [ ] Virtual environment activated (if using)
- [ ] In correct directory
- [ ] Config.py has valid credentials
- [ ] CSV file exists and has data

### Run the Tool
- [ ] Executed: `python compareLangCaches.py`
- [ ] Saw connection success messages
- [ ] Saw data loading success message
- [ ] Phase 1 (population) completed
- [ ] Phase 2 (search) completed
- [ ] No error messages

### Verify Results
- [ ] Output files created
- [ ] `output_matches.csv` exists
- [ ] `output_matches{threshold}.csv` files exist
- [ ] Files contain data (not empty)
- [ ] Hit ratios > 0%
- [ ] Distance values between 0 and 1

## ✅ Configuration Verification

### Config.py Checklist
- [ ] `LANGCACHE_SERVER_URL` is correct (https://...)
- [ ] At least 2 services configured
- [ ] Each service has unique key (e.g., "service1", "service2")
- [ ] Each service has descriptive name
- [ ] Each service has valid cache_id
- [ ] Each service has valid api_key
- [ ] No placeholder values remain

### Data File Checklist
- [ ] File named `transcriptions_uniques.csv`
- [ ] First row is header: `transcription`
- [ ] Has at least 10 data rows
- [ ] No empty rows
- [ ] UTF-8 encoding
- [ ] One text entry per row

### Script Configuration Checklist
- [ ] `NUM_THREADS` appropriate for your system (default: 50)
- [ ] `BATCH_SIZE` appropriate for your memory (default: 200)
- [ ] `SIMILARITY_THRESHOLD_start` set (default: 91)
- [ ] `SIMILARITY_THRESHOLD_end` set (default: 94)
- [ ] `SKIP_POPULATION` correct for your use case
- [ ] `MAX_ENTRIES` set for testing or None for all

## ✅ Troubleshooting Checklist

If you encounter issues, check:

### Connection Issues
- [ ] Server URL is correct and accessible
- [ ] Cache IDs are valid
- [ ] API keys are valid and not expired
- [ ] Network connectivity is working
- [ ] Firewall not blocking connections

### Data Issues
- [ ] CSV file exists in correct location
- [ ] CSV file has correct format
- [ ] CSV file is not corrupted
- [ ] File encoding is UTF-8
- [ ] No special characters causing issues

### Performance Issues
- [ ] Not hitting API rate limits
- [ ] Thread count not too high
- [ ] Batch size not too large
- [ ] Enough memory available
- [ ] Network speed adequate

### Result Issues
- [ ] Caches were populated (Phase 1 ran)
- [ ] Similarity threshold not too high
- [ ] Data in caches matches search data
- [ ] Services are responding correctly

## ✅ Production Run Checklist

After successful test run:

### Preparation
- [ ] Test run completed successfully
- [ ] Results reviewed and understood
- [ ] Configuration optimized if needed
- [ ] Ready for full dataset

### Configuration Updates
- [ ] Set `SKIP_POPULATION = True` (if caches populated)
- [ ] Set `MAX_ENTRIES = None` (for all data)
- [ ] Adjusted `NUM_THREADS` if needed
- [ ] Adjusted `BATCH_SIZE` if needed

### Run Production
- [ ] Executed full run
- [ ] Monitored progress
- [ ] No errors occurred
- [ ] All output files generated
- [ ] Results look reasonable

### Post-Run
- [ ] Backed up output files
- [ ] Analyzed results
- [ ] Documented findings
- [ ] Shared results with team

## ✅ Maintenance Checklist

### Regular Maintenance
- [ ] Keep dependencies updated
- [ ] Rotate API keys periodically
- [ ] Archive old output files
- [ ] Update documentation if needed

### Before Each Run
- [ ] Verify credentials still valid
- [ ] Check data file is current
- [ ] Review configuration settings
- [ ] Ensure enough disk space

## 🎉 Completion

When all checklists are complete:
- ✅ Tool is properly installed
- ✅ Configuration is correct
- ✅ Test run successful
- ✅ Results verified
- ✅ Ready for production use

## 📞 Need Help?

If any checklist item fails:
1. Review relevant documentation section
2. Check troubleshooting guide
3. Enable DEBUG_TRACE for details
4. Contact tool maintainer or LangCache admin

## 📝 Notes

Use this space for your own notes:

```
Date of setup: _______________
Configured by: _______________
Services compared: _______________
Data source: _______________
Issues encountered: _______________
Resolution: _______________
```

---

**Congratulations!** 🎉 You're all set up and ready to compare LangCache configurations!


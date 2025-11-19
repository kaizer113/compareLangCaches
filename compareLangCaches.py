#!/usr/bin/env python3
"""
LangCache Population and Comparison Tool
========================================

A comprehensive tool for comparing different LangCache configurations by populating
and searching multiple cache instances with the same dataset.

Purpose:
--------
Compare the performance and accuracy of different LangCache configurations:
- Different indexing strategies (FLAT vs HNSW)
- Different HNSW tuning parameters
- Different embedding models
- Different similarity thresholds

Workflow:
---------
1. POPULATE PHASE (Optional): Load unique entries from CSV and write to all caches
2. SEARCH PHASE: Search all entries in all caches and record 2nd-best matches
3. ANALYSIS: Generate CSV reports with match comparisons and statistics

Input:
------
- transcriptions_uniques.csv: CSV file with a 'transcription' column containing unique text entries
- config.py: Configuration file with LangCache service credentials

Output:
-------
- output_matches{threshold}.csv: Detailed match results for each similarity threshold
  Columns: Original Entry, Cache1 Match, Cache1 Distance, Cache2 Match, Cache2 Distance, etc.
- output_matches.csv: Summary statistics across all thresholds
  Columns: Threshold, Hit Ratios, Average Distances, Median Distances, etc.

Configuration:
--------------
Edit the configuration section below to customize:
- Input file path
- Number of threads for parallel processing
- Batch size for processing
- Skip population phase if caches are already populated
- Limit number of entries for testing
- Similarity threshold range

Requirements:
-------------
- Python 3.7+
- langcache library
- httpx with retry support
- CSV file with transcription data
- Valid LangCache service credentials in config.py

Author: Redis Team
License: MIT
"""

import json
import time
import csv
import threading
import concurrent.futures
import statistics
from typing import List, Optional, Tuple
from langcache import LangCache
from langcache.models import SearchStrategy
import logging
import config
import httpx
from httpx_retries import RetryTransport, Retry


# Disable logging
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("transformers").setLevel(logging.WARNING)
logging.getLogger("sentence_transformers").setLevel(logging.WARNING)

# ============================================================================
# Configuration
# ============================================================================

# LangCache Configuration
# -----------------------
# These values are loaded from config.py - edit that file to configure your services
LANGCACHE_SERVER_URL = config.LANGCACHE_SERVER_URL
LANGCACHE_SERVICES = config.LANGCACHE_SERVICES

# Similarity Threshold Range
# --------------------------
# The tool will test multiple similarity thresholds from start to end (exclusive)
# Values are in percentage (91 = 0.91 = 91% similarity)
# Example: 91 to 94 will test thresholds: 0.91, 0.92, 0.93
SIMILARITY_THRESHOLD_start = 91
SIMILARITY_THRESHOLD_end = 94

# Output Configuration
# -------------------
OUTPUT_CSV_FILENAME = "output_matches"  # Base name for output files

# Input Configuration
# ------------------
INPUT_FILE = "transcriptions_uniques.csv"  # CSV file with 'transcription' column

# Processing Configuration
# ------------------------
NUM_THREADS = 50  # Number of parallel threads (adjust based on your system and API limits)
BATCH_SIZE = 200  # Number of entries per batch (larger = better throughput, more memory)

# Phase Control
# -------------
SKIP_POPULATION = True  # Set to False to populate caches (Phase 1), True to skip if already populated

# Testing/Debugging Options
# -------------------------
MAX_ENTRIES = 10000  # Limit number of entries to process (None = process all, number = limit for testing)
SKIP_FIRST_N_ENTRIES = 0  # Skip first N entries (useful for resuming or testing different data ranges)
DEBUG_TRACE = False  # Enable detailed logging for troubleshooting (very verbose)

# ============================================================================
# Global Variables
# ============================================================================

langcache_clients = {}
stats_lock = threading.Lock()
stats = {
    'populate_writes_hnsw': 0,
    'populate_writes_hnsw_tuned': 0,
    'populate_writes_flat': 0,
    'populate_errors': 0
}

search_stats_lock = threading.Lock()
search_stats = {
    'search_hits_hnsw': 0,
    'search_hits_hnsw_tuned': 0,
    'search_hits_flat': 0,
    'search_misses_hnsw': 0,
    'search_misses_hnsw_tuned': 0,
    'search_misses_flat': 0,
    'search_errors': 0,
    'different_results': 0,
    'distances_hnsw': [],
    'distances_hnsw_tuned': [],
    'distances_flat': []
}

def initialize_langcache_services():
    """
    Initialize LangCache clients for all configured services.

    Creates HTTP clients with retry logic and tests connectivity to each service.

    Returns:
        bool: True if all services connected successfully, False otherwise

    Side Effects:
        Populates the global langcache_clients dictionary with initialized clients
    """
    global langcache_clients

    print(f"\n🔄 Connecting to LangCache services at {LANGCACHE_SERVER_URL}...")

    for service_key, config in LANGCACHE_SERVICES.items():
        try:
            print(f"   🔄 Connecting to {config['name']} ({service_key})...")

            # Configure retry strategy for resilience
            retry_strategy = Retry(
                total=3,  # Total number of retries
            )
            transport = RetryTransport(retry=retry_strategy)

            # Create HTTP client with timeout and retry support
            http_client = httpx.Client(timeout=2, transport=transport)
            client = LangCache(
                client=http_client,
                server_url=LANGCACHE_SERVER_URL,
                cache_id=config['cache_id'],
                api_key=config['api_key']
            )

            # Test connection with a simple search
            client.search(
                prompt="test_connection_query",
                similarity_threshold=0.5
            )

            langcache_clients[service_key] = client
            print(f"   ✅ {config['name']} connected successfully")

        except Exception as e:
            print(f"   ❌ {config['name']} connection failed: {e}")
            return False

    print(f"✅ All LangCache services connected successfully")
    return True


def search_cache(service_key: str, query: str, similarity_threshold: float) -> Optional[tuple]:
    """
    Search a cache and return the 2nd-best match with its distance.

    Why 2nd result? The 1st result is typically an exact match (the query itself),
    so we return the 2nd result to find the most similar *different* entry.

    Args:
        service_key: Key identifying which cache service to search (e.g., 'blue', 'green')
        query: The text query to search for
        similarity_threshold: Minimum similarity score (0.0 to 1.0) for matches

    Returns:
        Optional[tuple]: (response_text, distance) if a 2nd match is found, None otherwise

    Note:
        - Returns None if service not found, search fails, or less than 2 results
        - Handles different response formats (JSON strings, plain text)
        - Tries multiple attribute names for distance/score for compatibility
    """
    if service_key not in langcache_clients:
        return None

    client = langcache_clients[service_key]

    try:
        if DEBUG_TRACE:
            print(f"    🔍 [{service_key}] Starting search for: {query[:50]}...")

        results = client.search(
            prompt=query,
            similarity_threshold=similarity_threshold,
            search_strategies=[SearchStrategy.SEMANTIC]
        )

        if DEBUG_TRACE:
            print(f"    ✅ [{service_key}] Search complete")

        if results and hasattr(results, 'data') and results.data:
            # We want the 2nd result (index 1), skipping the exact match at index 0
            if len(results.data) >= 2:
                result = results.data[1]  # Get 2nd result
                response = getattr(result, 'response', None)
                # Try different attribute names for distance/score (API compatibility)
                distance = getattr(result, 'distance', None) or getattr(result, 'score', None) or getattr(result, 'similarity', None) or getattr(result, 'vector_distance', None)

                if response:
                    # Extract plain text from response (handle JSON-encoded responses)
                    if isinstance(response, str):
                        try:
                            import json
                            response_obj = json.loads(response)
                            if isinstance(response_obj, dict) and 'query' in response_obj:
                                response_text = response_obj['query']
                            else:
                                response_text = response
                        except (json.JSONDecodeError, ValueError):
                            response_text = response
                    else:
                        response_text = str(response)

                    if DEBUG_TRACE:
                        print(f"    📊 [{service_key}] Found 2nd result with distance {distance}")

                    return (response_text, distance)

            if DEBUG_TRACE:
                print(f"    📊 [{service_key}] Less than 2 results found")

            return None

        if DEBUG_TRACE:
            print(f"    📊 [{service_key}] No matches found")

        return None

    except Exception as e:
        print(f"⚠️  Search error for {service_key}: {e}")
        import traceback
        if DEBUG_TRACE:
            traceback.print_exc()
        return None


def write_to_cache(service_key: str, query: str, response: str) -> bool:
    """
    Write a query-response pair to a cache.

    Args:
        service_key: Key identifying which cache service to write to
        query: The query/prompt text
        response: The response text (typically same as query for this tool)

    Returns:
        bool: True if write succeeded, False otherwise
    """
    if service_key not in langcache_clients:
        return False

    client = langcache_clients[service_key]

    try:
        client.set(prompt=query, response=response)
        return True
    except Exception as e:
        print(f"⚠️  Write error for {service_key}: {e}")
        return False


def load_unique_transcriptions() -> List[str]:
    """Load unique transcriptions from CSV file"""
    print(f"\n🔄 Loading unique transcriptions from {INPUT_FILE}...")
    if SKIP_FIRST_N_ENTRIES > 0:
        print(f"   ⏭️  Skipping first {SKIP_FIRST_N_ENTRIES:,} entries...")

    transcriptions = []
    skipped_count = 0
    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)

            # Skip header row
            next(csv_reader, None)

            for row in csv_reader:
                # Check if row has data and the transcription field is not empty
                if row and len(row) > 0 and row[0].strip():
                    # Skip first N entries if configured
                    if SKIP_FIRST_N_ENTRIES > 0 and skipped_count < SKIP_FIRST_N_ENTRIES:
                        skipped_count += 1
                        continue

                    transcriptions.append(row[0].strip())

                    # Limit entries for testing
                    if MAX_ENTRIES and len(transcriptions) >= MAX_ENTRIES:
                        break

        print(f"✅ Loaded {len(transcriptions):,} unique transcriptions")
        if SKIP_FIRST_N_ENTRIES > 0:
            print(f"   (Skipped first {SKIP_FIRST_N_ENTRIES:,} entries)")
        if MAX_ENTRIES and len(transcriptions) >= MAX_ENTRIES:
            print(f"   (Limited to first {MAX_ENTRIES} for testing)")
        return transcriptions

    except FileNotFoundError:
        print(f"❌ {INPUT_FILE} file not found")
        print(f"💡 Make sure the CSV file exists in the current directory")
        return []
    except Exception as e:
        print(f"❌ Error loading transcriptions: {e}")
        return []


def populate_batch(batch: List[str], batch_num: int, total_batches: int, start_time: float):
    """Populate a batch of transcriptions to all three caches"""
    local_stats = {
        'hnsw_writes': 0,
        'hnsw_tuned_writes': 0,
        'flat_writes': 0,
        'errors': 0
    }

    for transcription in batch:
        # Write to all three caches
        hnsw_success = write_to_cache("blue", transcription, transcription)
        hnsw_tuned_success = write_to_cache("blue_tuned", transcription, transcription)
        flat_success = write_to_cache("green", transcription, transcription)

        if hnsw_success:
            local_stats['hnsw_writes'] += 1
        else:
            local_stats['errors'] += 1

        if hnsw_tuned_success:
            local_stats['hnsw_tuned_writes'] += 1
        else:
            local_stats['errors'] += 1

        if flat_success:
            local_stats['flat_writes'] += 1
        else:
            local_stats['errors'] += 1

    # Update global stats
    with stats_lock:
        stats['populate_writes_hnsw'] += local_stats['hnsw_writes']
        stats['populate_writes_hnsw_tuned'] += local_stats['hnsw_tuned_writes']
        stats['populate_writes_flat'] += local_stats['flat_writes']
        stats['populate_errors'] += local_stats['errors']

        # Progress update
        total_processed = stats['populate_writes_hnsw']
        elapsed = time.time() - start_time
        rate = total_processed / elapsed if elapsed > 0 else 0

        print(f"📊 Batch {batch_num}/{total_batches} complete | "
              f"Total: {total_processed:,} | "
              f"Rate: {rate:.1f} entries/sec | "
              f"HNSW: {stats['populate_writes_hnsw']}, "
              f"HNSW Tuned: {stats['populate_writes_hnsw_tuned']}, "
              f"FLAT: {stats['populate_writes_flat']}, "
              f"Errors: {stats['populate_errors']}")

    return local_stats


def populate_caches(transcriptions: List[str]):
    """Phase 1: Populate all three caches with all unique transcriptions using multi-threading"""
    print(f"\n🚀 PHASE 1: Populating all three caches with {len(transcriptions):,} unique entries...")
    print(f"📊 Using {NUM_THREADS} threads with batch size {BATCH_SIZE}")

    start_time = time.time()

    # Split into batches
    batches = [transcriptions[i:i + BATCH_SIZE] for i in range(0, len(transcriptions), BATCH_SIZE)]
    total_batches = len(batches)

    print(f"📦 Created {total_batches} batches")

    # Process batches in parallel
    with concurrent.futures.ThreadPoolExecutor(max_workers=NUM_THREADS) as executor:
        futures = [
            executor.submit(populate_batch, batch, i+1, total_batches, start_time)
            for i, batch in enumerate(batches)
        ]

        # Wait for all to complete
        concurrent.futures.wait(futures)

    total_time = time.time() - start_time
    print(f"\n✅ Phase 1 complete in {total_time:.2f}s")
    print(f"   • HNSW writes: {stats['populate_writes_hnsw']:,}")
    print(f"   • HNSW Tuned writes: {stats['populate_writes_hnsw_tuned']:,}")
    print(f"   • FLAT writes: {stats['populate_writes_flat']:,}")
    print(f"   • Errors: {stats['populate_errors']:,}")
    print(f"   • Average rate: {len(transcriptions)/total_time:.1f} entries/sec")


def search_batch(batch: List[str], batch_num: int, total_batches: int, start_time: float, csv_writer, csv_lock, similarity_threshold: float):
    """Search a batch of transcriptions in all three caches and write directly to CSV"""
    if DEBUG_TRACE:
        print(f"\n🔄 Starting batch {batch_num}/{total_batches} with {len(batch)} entries")

    local_stats = {
        'hnsw_hits': 0,
        'hnsw_tuned_hits': 0,
        'flat_hits': 0,
        'hnsw_misses': 0,
        'hnsw_tuned_misses': 0,
        'flat_misses': 0,
        'different': 0,
        'distances_hnsw': [],
        'distances_hnsw_tuned': [],
        'distances_flat': []
    }

    batch_results = []

    for idx, transcription in enumerate(batch):
        if DEBUG_TRACE:
            print(f"  📝 Entry {idx+1}/{len(batch)}: {transcription[:50]}...")

        # Search all three caches - returns (response, distance) tuple or None
        hnsw_result = search_cache("blue", transcription, similarity_threshold)
        hnsw_tuned_result = search_cache("blue_tuned", transcription, similarity_threshold)
        flat_result = search_cache("green", transcription, similarity_threshold)

        # Track results and collect distances for hits
        if hnsw_result:
            local_stats['hnsw_hits'] += 1
            local_stats['distances_hnsw'].append(hnsw_result[1])
        else:
            local_stats['hnsw_misses'] += 1

        if hnsw_tuned_result:
            local_stats['hnsw_tuned_hits'] += 1
            local_stats['distances_hnsw_tuned'].append(hnsw_tuned_result[1])
        else:
            local_stats['hnsw_tuned_misses'] += 1

        if flat_result:
            local_stats['flat_hits'] += 1
            local_stats['distances_flat'].append(flat_result[1])
        else:
            local_stats['flat_misses'] += 1

        # Extract response and distance from tuples
        hnsw_response = hnsw_result[0] if hnsw_result else ""
        hnsw_distance = hnsw_result[1] if hnsw_result else ""
        hnsw_tuned_response = hnsw_tuned_result[0] if hnsw_tuned_result else ""
        hnsw_tuned_distance = hnsw_tuned_result[1] if hnsw_tuned_result else ""
        flat_response = flat_result[0] if flat_result else ""
        flat_distance = flat_result[1] if flat_result else ""

        # Check if results are different (any cache differs from others)
        all_responses = {hnsw_response, hnsw_tuned_response, flat_response}
        different = "YES" if len(all_responses) > 1 else "NO"
        if different == "YES":
            local_stats['different'] += 1

        # CSV row: Original, HNSW 2nd Match, HNSW Distance, HNSW Tuned 2nd Match, HNSW Tuned Distance, FLAT 2nd Match, FLAT Distance, Different
        batch_results.append([transcription, hnsw_response, hnsw_distance, hnsw_tuned_response, hnsw_tuned_distance, flat_response, flat_distance, different])

        if DEBUG_TRACE:
            print(f"  ✅ Entry {idx+1} complete: HNSW={'found' if hnsw_result else 'none'}, HNSW Tuned={'found' if hnsw_tuned_result else 'none'}, FLAT={'found' if flat_result else 'none'}, Different={different}")

    # Write batch results to CSV immediately
    with csv_lock:
        csv_writer.writerows(batch_results)

    # Update global stats
    with search_stats_lock:
        search_stats['search_hits_hnsw'] += local_stats['hnsw_hits']
        search_stats['search_hits_hnsw_tuned'] += local_stats['hnsw_tuned_hits']
        search_stats['search_hits_flat'] += local_stats['flat_hits']
        search_stats['search_misses_hnsw'] += local_stats['hnsw_misses']
        search_stats['search_misses_hnsw_tuned'] += local_stats['hnsw_tuned_misses']
        search_stats['search_misses_flat'] += local_stats['flat_misses']
        search_stats['different_results'] += local_stats['different']
        search_stats['distances_hnsw'].extend(local_stats['distances_hnsw'])
        search_stats['distances_hnsw_tuned'].extend(local_stats['distances_hnsw_tuned'])
        search_stats['distances_flat'].extend(local_stats['distances_flat'])

        # Progress update
        total_processed = search_stats['search_hits_hnsw'] + search_stats['search_misses_hnsw']
        elapsed = time.time() - start_time
        rate = total_processed / elapsed if elapsed > 0 else 0

        print(f"📊 Batch {batch_num}/{total_batches} complete | "
              f"Total: {total_processed:,} | "
              f"Rate: {rate:.1f} entries/sec | "
              f"HNSW hits: {search_stats['search_hits_hnsw']}, "
              f"HNSW Tuned hits: {search_stats['search_hits_hnsw_tuned']}, "
              f"FLAT hits: {search_stats['search_hits_flat']}")

    return len(batch_results)


def search_and_compare(transcriptions: List[str], SIMILARITY_THRESHOLD: int, statcsvfile):
    """Phase 2: Search all entries in all three caches and write directly to CSV using multi-threading"""
    OUTPUT_CSV= f"{OUTPUT_CSV_FILENAME}{SIMILARITY_THRESHOLD:.2f}.csv"
    print(f"\n🚀 PHASE 2: Searching {len(transcriptions):,} entries in all three caches...", flush=True)
    print(f"📊 Using {NUM_THREADS} threads with batch size {BATCH_SIZE}", flush=True)
    print(f"📝 Writing results directly to {OUTPUT_CSV}", flush=True)

    with search_stats_lock:
        search_stats['search_hits_hnsw'] = 0
        search_stats['search_hits_hnsw_tuned'] = 0
        search_stats['search_hits_flat'] = 0
        search_stats['search_misses_hnsw'] = 0
        search_stats['search_misses_hnsw_tuned'] = 0
        search_stats['search_misses_flat'] = 0
        search_stats['different_results'] = 0
        search_stats['distances_hnsw'] = []
        search_stats['distances_hnsw_tuned'] = []
        search_stats['distances_flat'] = []
    start_time = time.time()

    # Split into batches
    batches = [transcriptions[i:i + BATCH_SIZE] for i in range(0, len(transcriptions), BATCH_SIZE)]
    total_batches = len(batches)

    print(f"📦 Created {total_batches} batches", flush=True)
    print(f"⏳ Starting search... (this may take a while)", flush=True)

    # Open CSV file and write header
    csv_lock = threading.Lock()
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as csvfile:
        csv_writer = csv.writer(csvfile)
        csv_writer.writerow(['Original Entry', 'HNSW 2nd Match', 'HNSW Distance', 'HNSW Tuned 2nd Match', 'HNSW Tuned Distance', 'FLAT 2nd Match', 'FLAT Distance', 'Different'])
        csvfile.flush()  # Flush header immediately

        # Process batches in parallel, writing directly to CSV
        with concurrent.futures.ThreadPoolExecutor(max_workers=NUM_THREADS) as executor:
            futures = [
                executor.submit(search_batch, batch, i+1, total_batches, start_time, csv_writer, csv_lock, SIMILARITY_THRESHOLD)
                for i, batch in enumerate(batches)
            ]

            # Wait for all to complete
            concurrent.futures.wait(futures)

    total_time = time.time() - start_time
    total_searches = len(transcriptions)

    with search_stats_lock:
        different_pct = (search_stats['different_results'] / total_searches * 100) if total_searches > 0 else 0

        # Calculate hit ratios
        total_hnsw = search_stats['search_hits_hnsw'] + search_stats['search_misses_hnsw']
        total_hnsw_tuned = search_stats['search_hits_hnsw_tuned'] + search_stats['search_misses_hnsw_tuned']
        total_flat = search_stats['search_hits_flat'] + search_stats['search_misses_flat']

        hnsw_hit_ratio = (search_stats['search_hits_hnsw'] / total_hnsw * 100) if total_hnsw > 0 else 0
        hnsw_tuned_hit_ratio = (search_stats['search_hits_hnsw_tuned'] / total_hnsw_tuned * 100) if total_hnsw_tuned > 0 else 0
        flat_hit_ratio = (search_stats['search_hits_flat'] / total_flat * 100) if total_flat > 0 else 0

        # Calculate distance statistics (median and average)
        hnsw_median = statistics.median(search_stats['distances_hnsw']) if search_stats['distances_hnsw'] else 0
        hnsw_avg = statistics.mean(search_stats['distances_hnsw']) if search_stats['distances_hnsw'] else 0
        hnsw_tuned_median = statistics.median(search_stats['distances_hnsw_tuned']) if search_stats['distances_hnsw_tuned'] else 0
        hnsw_tuned_avg = statistics.mean(search_stats['distances_hnsw_tuned']) if search_stats['distances_hnsw_tuned'] else 0
        flat_median = statistics.median(search_stats['distances_flat']) if search_stats['distances_flat'] else 0
        flat_avg = statistics.mean(search_stats['distances_flat']) if search_stats['distances_flat'] else 0

        print(f"\n✅ Phase 2 complete in {total_time:.2f}s", flush=True)
        print(f"   • HNSW hits: {search_stats['search_hits_hnsw']} / misses: {search_stats['search_misses_hnsw']} (Hit Ratio: {hnsw_hit_ratio:.2f}%, Avg Dist: {hnsw_avg:.4f}, Median Dist: {hnsw_median:.4f})", flush=True)
        print(f"   • HNSW Tuned hits: {search_stats['search_hits_hnsw_tuned']} / misses: {search_stats['search_misses_hnsw_tuned']} (Hit Ratio: {hnsw_tuned_hit_ratio:.2f}%, Avg Dist: {hnsw_tuned_avg:.4f}, Median Dist: {hnsw_tuned_median:.4f})", flush=True)
        print(f"   • FLAT hits: {search_stats['search_hits_flat']} / misses: {search_stats['search_misses_flat']} (Hit Ratio: {flat_hit_ratio:.2f}%, Avg Dist: {flat_avg:.4f}, Median Dist: {flat_median:.4f})", flush=True)
        print(f"   • Different results: {search_stats['different_results']} / {total_searches} ({different_pct:.1f}%)", flush=True)
        print(f"   • Average rate: {len(transcriptions)/total_time:.1f} entries/sec", flush=True)
        print(f"   • Results written to {OUTPUT_CSV}", flush=True)

        # write threshold stats with hit ratios and distance statistics
        statcsv_writer = csv.writer(statcsvfile)
        statcsv_writer.writerow([
            SIMILARITY_THRESHOLD,
            search_stats['search_hits_hnsw'],
            search_stats['search_misses_hnsw'],
            f"{hnsw_hit_ratio:.2f}",
            f"{hnsw_avg:.4f}",
            f"{hnsw_median:.4f}",
            search_stats['search_hits_hnsw_tuned'],
            search_stats['search_misses_hnsw_tuned'],
            f"{hnsw_tuned_hit_ratio:.2f}",
            f"{hnsw_tuned_avg:.4f}",
            f"{hnsw_tuned_median:.4f}",
            search_stats['search_hits_flat'],
            search_stats['search_misses_flat'],
            f"{flat_hit_ratio:.2f}",
            f"{flat_avg:.4f}",
            f"{flat_median:.4f}",
            f"{different_pct:.1f}"
        ])
        statcsvfile.flush()  # Flush immediately

def print_usage_info():
    """Print usage information and configuration summary"""
    print("\n📋 Configuration Summary:")
    print(f"   • Input file: {INPUT_FILE}")
    print(f"   • Services to compare: {len(LANGCACHE_SERVICES)}")
    for key, service in LANGCACHE_SERVICES.items():
        print(f"     - {key}: {service['name']}")
    print(f"   • Similarity thresholds: {SIMILARITY_THRESHOLD_start/100:.2f} to {(SIMILARITY_THRESHOLD_end-1)/100:.2f}")
    print(f"   • Max entries: {MAX_ENTRIES if MAX_ENTRIES else 'All'}")
    print(f"   • Threads: {NUM_THREADS}")
    print(f"   • Batch size: {BATCH_SIZE}")
    print(f"   • Skip population: {SKIP_POPULATION}")
    print(f"   • Debug trace: {DEBUG_TRACE}")


def main():
    """
    Main entry point for the LangCache comparison tool.

    Workflow:
    1. Initialize connections to all LangCache services
    2. Load transcription data from CSV
    3. (Optional) Populate all caches with data
    4. Search all entries across all caches
    5. Generate comparison reports
    """
    print("🚀 LangCache Population and Comparison Tool", flush=True)
    print("=" * 70, flush=True)

    # Print configuration summary
    print_usage_info()

    try:
        # Initialize LangCache services
        print("\n🔄 Initializing LangCache services...", flush=True)
        if not initialize_langcache_services():
            print("\n❌ Failed to initialize LangCache services", flush=True)
            print("💡 Check your config.py file and verify:")
            print("   • LANGCACHE_SERVER_URL is correct")
            print("   • cache_id and api_key values are valid")
            print("   • Network connectivity to the server")
            return

        # Load unique transcriptions
        transcriptions = load_unique_transcriptions()
        if not transcriptions:
            print("\n❌ No transcriptions loaded")
            print("💡 Make sure transcriptions_uniques.csv exists and has data")
            return

        # Phase 1: Populate all caches (optional)
        if SKIP_POPULATION:
            print("\n⏭️  Skipping Phase 1 (population) - caches already populated")
            print("💡 Set SKIP_POPULATION = False to populate caches")
        else:
            populate_caches(transcriptions)

        # Phase 2: Search and compare (writes directly to CSV)


        with open(OUTPUT_CSV_FILENAME + ".csv", 'w', newline='', encoding='utf-8') as statcsvfile:
            statcsv_writer = csv.writer(statcsvfile)
            statcsv_writer.writerow([
                'similarity',
                'HNSW Hits',
                'HNSW misses',
                'HNSW Hit Ratio %',
                'HNSW Avg Distance',
                'HNSW Median Distance',
                'HNSW Tuned Hits',
                'HNSW Tuned misses',
                'HNSW Tuned Hit Ratio %',
                'HNSW Tuned Avg Distance',
                'HNSW Tuned Median Distance',
                'FLAT hits',
                'FLAT misses',
                'FLAT Hit Ratio %',
                'FLAT Avg Distance',
                'FLAT Median Distance',
                'Different results %'
            ])
            statcsvfile.flush()  # Flush header immediately

            for SIMILARITY_THRESHOLD in range (SIMILARITY_THRESHOLD_start, SIMILARITY_THRESHOLD_end):
                OUTPUT_CSV = f"output_matches{(SIMILARITY_THRESHOLD/100):.2f}.csv"
                print(f"\n📊 Testing threshold: {SIMILARITY_THRESHOLD/100:.2f}")
                search_and_compare(transcriptions, SIMILARITY_THRESHOLD/100, statcsvfile)

        # Print final summary
        print("\n" + "=" * 70)
        print("🎉 All comparisons complete!")
        print("\n📁 Output files generated:")
        print(f"   • {OUTPUT_CSV_FILENAME}.csv - Summary statistics")
        for threshold in range(SIMILARITY_THRESHOLD_start, SIMILARITY_THRESHOLD_end):
            print(f"   • output_matches{(threshold/100):.2f}.csv - Detailed results")
        print("\n💡 Next steps:")
        print("   1. Open the CSV files in Excel or Google Sheets")
        print("   2. Compare hit ratios across different cache configurations")
        print("   3. Analyze distance metrics to understand similarity")
        print("   4. Review entries with different results across caches")
        print("\n✅ Analysis complete! Happy comparing! 🚀")

    except KeyboardInterrupt:
        print("\n⚠️  Script interrupted by user")
        print("💡 Partial results may have been saved to CSV files")
    except Exception as e:
        print(f"\n❌ Script failed: {e}")
        print("\n💡 Troubleshooting tips:")
        print("   • Check config.py for correct credentials")
        print("   • Verify transcriptions_uniques.csv exists and is valid")
        print("   • Enable DEBUG_TRACE = True for detailed error logs")
        print("   • Review SETUP.md for configuration help")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()


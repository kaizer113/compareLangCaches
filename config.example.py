"""
LangCache Comparison Tool - Example Configuration
=================================================

INSTRUCTIONS FOR TEAMMATES:
1. Copy this file to 'config.py'
2. Replace all placeholder values with your actual credentials
3. Add or remove cache services as needed for your comparison

DO NOT commit config.py with real credentials to version control!
"""

# ============================================================================
# LangCache Server Configuration
# ============================================================================

# Replace with your LangCache server URL
LANGCACHE_SERVER_URL = "https://your-langcache-server.example.com"

# ============================================================================
# LangCache Services Configuration
# ============================================================================

# Configure 2 or more cache services to compare
# Each service needs: name (descriptive), cache_id, and api_key

LANGCACHE_SERVICES = {
    # Example Service 1: FLAT index
    "flat": {
        "name": "FLAT Index",
        "cache_id": "your-flat-cache-id-here",
        "api_key": "your-flat-api-key-here"
    },
    
    # Example Service 2: HNSW with default parameters
    "hnsw_default": {
        "name": "HNSW Default",
        "cache_id": "your-hnsw-cache-id-here",
        "api_key": "your-hnsw-api-key-here"
    },
    
    # Example Service 3: HNSW with tuned parameters
    "hnsw_tuned": {
        "name": "HNSW Tuned (M=32, ef=200)",
        "cache_id": "your-hnsw-tuned-cache-id-here",
        "api_key": "your-hnsw-tuned-api-key-here"
    }
    
    # Add more services as needed...
}

# ============================================================================
# Optional: Redis Configuration (for reference)
# ============================================================================

# These are not currently used by the comparison tool but kept for reference
# if you need to integrate with Redis directly

REDIS_OSS = {
    "host": "localhost",
    "port": 6379,
    "password": ""
}

REDIS_CLOUD = {
    "host": "your-redis-cloud-host.example.com",
    "port": 12060,
    "password": "your-redis-password"
}

# ============================================================================
# Configuration Tips
# ============================================================================

"""
TIPS FOR EFFECTIVE COMPARISONS:

1. Service Keys:
   - Use descriptive keys like "flat", "hnsw_default", "hnsw_tuned"
   - Keys are used in output CSV column headers
   - Keep them short but meaningful

2. Service Names:
   - Use clear, descriptive names
   - Include key parameters in the name (e.g., "HNSW M=32 ef=200")
   - Names appear in console output and help identify results

3. Number of Services:
   - Minimum: 2 services (for comparison)
   - Recommended: 2-4 services (for clarity)
   - Maximum: No hard limit, but more services = wider CSV output

4. Cache IDs and API Keys:
   - Get these from your LangCache administrator
   - Each cache should have the same data for fair comparison
   - Use different cache instances for different configurations

5. Testing Setup:
   - Start with 2 services to verify the tool works
   - Add more services once you're comfortable with the workflow
   - Use descriptive names to track which configuration is which

EXAMPLE COMPARISON SCENARIOS:

Scenario 1: Index Type Comparison
- Service 1: FLAT index
- Service 2: HNSW index
Goal: Compare accuracy vs speed trade-offs

Scenario 2: HNSW Parameter Tuning
- Service 1: HNSW (M=16, ef=100) - default
- Service 2: HNSW (M=32, ef=200) - higher accuracy
- Service 3: HNSW (M=8, ef=50) - faster search
Goal: Find optimal HNSW parameters

Scenario 3: Embedding Model Comparison
- Service 1: Cache with model A
- Service 2: Cache with model B
Goal: Compare different embedding models
"""


#!/usr/bin/env python
"""Check database and reindex menu embeddings."""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

# First, let's check menu items using the manager API
print("=" * 60)
print("Checking menu items in database...")
print("=" * 60)

# We need to manually check if there's any menu data
# Let me create a test menu item and then reindex

# First, let's try to reindex all menu embeddings
print("\n" + "=" * 60)
print("Reindexing all menu embeddings...")
print("=" * 60)
try:
    response = requests.post(f"{BASE_URL}/ai/semantic/reindex-menu")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    if response.status_code == 200:
        data = response.json()
        if data.get("indexed_count") == 0:
            print("\n⚠️  No menu items found! The database appears to be empty.")
            print("You need to:")
            print("1. Create a restaurant")
            print("2. Add menu items to that restaurant")
            print("3. Then the semantic search will work")
        else:
            print(f"\n✓ Successfully indexed {data['indexed_count']} menu items!")
except Exception as e:
    print(f"Error: {e}")

# Now test the search again
print("\n" + "=" * 60)
print("Testing semantic search again...")
print("=" * 60)
try:
    response = requests.get(
        f"{BASE_URL}/ai/semantic/search",
        params={"query": "pizza", "limit": 10, "min_similarity": 0.0}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {len(data['results'])} results")
    if data['results']:
        print("Results:")
        for item in data['results']:
            print(f"  - {item['name']} (similarity: {item['similarity']:.3f})")
    else:
        print("Still no results found.")
except Exception as e:
    print(f"Error: {e}")

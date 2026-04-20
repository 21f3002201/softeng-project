#!/usr/bin/env python
"""Test the semantic search endpoint."""
import requests
import json
from uuid import uuid4

BASE_URL = "http://127.0.0.1:8000"

# Test 1: Basic semantic search without restaurant_id
print("=" * 60)
print("Test 1: Semantic search for 'pizza' (no restaurant_id)")
print("=" * 60)
try:
    response = requests.get(
        f"{BASE_URL}/ai/semantic/search",
        params={"query": "pizza"}
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")

print("\n")

# Test 2: Check AI health
print("=" * 60)
print("Test 2: Check AI module health")
print("=" * 60)
try:
    response = requests.get(f"{BASE_URL}/ai/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")

print("\n")

# Test 3: Try with specific restaurant_id (fake UUID)
print("=" * 60)
print("Test 3: Semantic search with restaurant_id")
print("=" * 60)
fake_restaurant_id = "00000000-0000-0000-0000-000000000001"
try:
    response = requests.get(
        f"{BASE_URL}/ai/semantic/search",
        params={
            "query": "pizza",
            "restaurant_id": fake_restaurant_id,
            "limit": 5,
            "min_similarity": 0.3
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")

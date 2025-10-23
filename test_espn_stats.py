import requests
import json

print("Testing ESPN Stats API...")
print("=" * 80)

# Test with a known player ID (Shai Gilgeous-Alexander from our earlier test)
player_id = "4277901"  # This should be Shai's ESPN ID
player_name = "Shai Gilgeous-Alexander"

print(f"\nTesting with {player_name} (ID: {player_id})")

# Try ESPN stats endpoint
url = f"http://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/seasons/2024/athletes/{player_id}/statistics/0"

print(f"\nURL: {url}")

response = requests.get(url, timeout=10)
print(f"Status: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    print("Success! Response structure:")
    print(f"Keys: {list(data.keys())}")
    
    if 'splits' in data:
        print(f"\nSplits found: {list(data['splits'].keys())}")
        
        if 'categories' in data['splits']:
            print(f"Categories: {len(data['splits']['categories'])}")
            for i, cat in enumerate(data['splits']['categories'][:3]):
                print(f"  {i}: {cat.get('name', 'Unknown')}")
                if 'stats' in cat:
                    print(f"    Stats: {len(cat['stats'])}")
                    for stat in cat['stats'][:5]:
                        print(f"      - {stat.get('name', 'Unknown')}: {stat.get('value', 'N/A')}")
    else:
        print("No splits data found")
        print(f"Available keys: {list(data.keys())}")
        
        # Show first 500 chars of response
        print(f"\nResponse preview: {str(data)[:500]}...")
else:
    print(f"Error: {response.status_code}")
    print(f"Response: {response.text[:500]}")

print("\n" + "=" * 80)

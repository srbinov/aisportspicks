import requests
import json

ODDS_API_KEY = 'ef07aa01aee4bd21a6f36a933729d6dc'
ODDS_API_BASE = 'https://api.the-odds-api.com/v4'

print("Testing The Odds API...")
print("=" * 80)

# Check available sports
print("\n1. Checking available sports...")
url = f"{ODDS_API_BASE}/sports"
params = {'apiKey': ODDS_API_KEY}
response = requests.get(url, params=params)

if response.status_code == 200:
    sports = response.json()
    nba_sports = [s for s in sports if 'basketball' in s['key'].lower() and 'nba' in s['key'].lower()]
    print(f"Found {len(nba_sports)} NBA sport(s):")
    for sport in nba_sports:
        print(f"  - {sport['key']}: {sport['title']} (Active: {sport['active']})")
else:
    print(f"Error: {response.status_code}")

# Check NBA events
print("\n2. Fetching NBA events...")
url = f"{ODDS_API_BASE}/sports/basketball_nba/events"
params = {'apiKey': ODDS_API_KEY}
response = requests.get(url, params=params)

if response.status_code == 200:
    events = response.json()
    print(f"Found {len(events)} NBA event(s):")
    for event in events:
        print(f"\n  Event ID: {event['id']}")
        print(f"  {event['away_team']} @ {event['home_team']}")
        print(f"  Start: {event['commence_time']}")
else:
    print(f"Error: {response.status_code}")
    print(response.text)

# Check odds for first event if available
if response.status_code == 200 and len(events) > 0:
    first_event_id = events[0]['id']
    print(f"\n3. Checking odds/props for first event: {first_event_id}")
    
    url = f"{ODDS_API_BASE}/sports/basketball_nba/events/{first_event_id}/odds"
    params = {
        'apiKey': ODDS_API_KEY,
        'regions': 'us',
        'markets': 'player_points,player_rebounds,player_assists',
        'oddsFormat': 'american'
    }
    response = requests.get(url, params=params)
    
    if response.status_code == 200:
        odds_data = response.json()
        print(f"Success! Got odds data")
        
        if 'bookmakers' in odds_data:
            print(f"Found {len(odds_data['bookmakers'])} bookmaker(s)")
            
            for bookmaker in odds_data['bookmakers']:
                print(f"\n  Bookmaker: {bookmaker['title']}")
                print(f"  Markets: {len(bookmaker.get('markets', []))}")
                
                for market in bookmaker.get('markets', []):
                    print(f"\n    Market: {market['key']}")
                    print(f"    Outcomes: {len(market.get('outcomes', []))}")
                    
                    # Show first 3 outcomes
                    for outcome in market.get('outcomes', [])[:3]:
                        print(f"      - {outcome.get('description')}: {outcome.get('point')}")
        else:
            print("No bookmakers data")
            print(json.dumps(odds_data, indent=2)[:500])
    else:
        print(f"Error: {response.status_code}")
        print(response.text[:500])

print("\n" + "=" * 80)
print("API Test Complete!")

# Check remaining requests
print(f"\nAPI Key requests remaining: Check response headers")



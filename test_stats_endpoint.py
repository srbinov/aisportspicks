import requests
import json
import time

def get_nba_headers():
    return {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Referer': 'https://www.nba.com/',
        'Origin': 'https://www.nba.com',
        'x-nba-stats-origin': 'stats',
        'x-nba-stats-token': 'true'
    }

print("Testing different NBA stats endpoints for player vs opponent...")
print("=" * 80)

player_id = '1628369'  # Jayson Tatum
player_name = 'Jayson Tatum'
opponent_id = '1610612761'  # Toronto Raptors

# Try endpoint 1: playerdashboardbyopponent
print("\nTest 1: playerdashboardbyopponent")
url1 = "https://stats.nba.com/stats/playerdashboardbyopponent"
params1 = {
    'PlayerID': player_id,
    'Season': '2023-24',  # Try last full season
    'SeasonType': 'Regular Season',
    'DateFrom': '',
    'DateTo': '',
    'GameSegment': '',
    'LastNGames': '0',
    'Location': '',
    'MeasureType': 'Base',
    'Month': '0',
    'OpponentTeamID': '0',
    'Outcome': '',
    'PaceAdjust': 'N',
    'PerMode': 'Totals',
    'Period': '0',
    'PlusMinus': 'N',
    'Rank': 'N',
    'SeasonSegment': '',
    'VsDivision': '',
    'VsConference': ''
}

response1 = requests.get(url1, params=params1, headers=get_nba_headers(), timeout=10)
print(f"Status: {response1.status_code}")

if response1.status_code == 200:
    data = response1.json()
    print("Success! Result sets available:")
    if 'resultSets' in data:
        for i, rs in enumerate(data['resultSets']):
            print(f"  {i}. {rs['name']} - {len(rs['rowSet'])} rows")
        
        # Find opponent stats
        for rs in data['resultSets']:
            if rs['name'] == 'OverallPlayerDashboard' or 'Opponent' in rs['name']:
                print(f"\n{rs['name']} data:")
                print(f"Headers: {', '.join(rs['headers'][:15])}")
                if rs['rowSet']:
                    for row in rs['rowSet'][:5]:
                        if len(row) > 5:
                            print(f"  Row: {row[:10]}")

time.sleep(1)

# Try endpoint 2: playergamelogs with opponent filter
print("\n\nTest 2: playergamelogs")
url2 = "https://stats.nba.com/stats/playergamelogs"
params2 = {
    'PlayerID': player_id,
    'Season': '2023-24',
    'SeasonType': 'Regular Season',
    'DateFrom': '',
    'DateTo': '',
    'GameSegment': '',
    'LastNGames': '0',
    'Location': '',
    'MeasureType': 'Base',
    'Month': '0',
    'OpponentTeamID': opponent_id,  # Filter by opponent
    'Outcome': '',
    'PaceAdjust': 'N',
    'PerMode': 'Totals',
    'Period': '0',
    'PlusMinus': 'N',
    'Rank': 'N',
    'SeasonSegment': ''
}

response2 = requests.get(url2, params=params2, headers=get_nba_headers(), timeout=10)
print(f"Status: {response2.status_code}")

if response2.status_code == 200:
    data = response2.json()
    if 'resultSets' in data and len(data['resultSets']) > 0:
        rs = data['resultSets'][0]
        print(f"Found {len(rs['rowSet'])} games")
        print(f"Headers: {', '.join(rs['headers'][:15])}")
        
        if rs['rowSet']:
            # Calculate totals
            headers = rs['headers']
            gp = len(rs['rowSet'])
            
            pts_idx = headers.index('PTS') if 'PTS' in headers else None
            reb_idx = headers.index('REB') if 'REB' in headers else None
            ast_idx = headers.index('AST') if 'AST' in headers else None
            
            if pts_idx:
                total_pts = sum(row[pts_idx] for row in rs['rowSet'] if row[pts_idx])
                print(f"\n{player_name} vs Toronto Raptors (2023-24):")
                print(f"  Games: {gp}")
                print(f"  Total Points: {total_pts}")
                print(f"  PPG: {total_pts/gp:.1f}")

print("\n" + "=" * 80)



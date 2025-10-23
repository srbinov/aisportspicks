import requests
from datetime import datetime
import json
import time

# Test with just one game to verify the API works

TEAM_INFO = {
    'Boston Celtics': {'abbr': 'BOS', 'id': '1610612738'},
    'Toronto Raptors': {'abbr': 'TOR', 'id': '1610612761'}
}

def get_nba_headers():
    return {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Referer': 'https://www.nba.com/',
        'Origin': 'https://www.nba.com',
        'x-nba-stats-origin': 'stats',
        'x-nba-stats-token': 'true'
    }

print("Testing NBA API endpoints...")
print("=" * 80)

# Test 1: Get Celtics roster
print("\nTest 1: Getting Boston Celtics roster...")
url = "https://stats.nba.com/stats/commonteamroster"
params = {
    'Season': '2024-25',
    'TeamID': '1610612738'
}

response = requests.get(url, params=params, headers=get_nba_headers(), timeout=10)
print(f"Status: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    if 'resultSets' in data and len(data['resultSets']) > 0:
        headers = data['resultSets'][0]['headers']
        rows = data['resultSets'][0]['rowSet']
        print(f"Found {len(rows)} players")
        print(f"\nFirst 3 players:")
        for i, row in enumerate(rows[:3]):
            player_id_idx = headers.index('PLAYER_ID')
            player_name_idx = headers.index('PLAYER')
            print(f"  {i+1}. {row[player_name_idx]} (ID: {row[player_id_idx]})")
        
        # Test 2: Get player stats vs opponent
        if rows:
            test_player_id = rows[0][player_id_idx]
            test_player_name = rows[0][player_name_idx]
            
            print(f"\nTest 2: Getting {test_player_name}'s career stats vs Toronto Raptors...")
            
            stats_url = "https://stats.nba.com/stats/playervsplayer"
            stats_params = {
                'PlayerID': test_player_id,
                'VsPlayerID': '0',
                'Season': 'All Time',
                'SeasonType': 'Regular Season',
                'TeamID': '0',
                'VsTeamID': '1610612761',  # Raptors
                'LastNGames': '0',
                'MeasureType': 'Base',
                'PerMode': 'Totals',
                'PlusMinus': 'N',
                'PaceAdjust': 'N',
                'Rank': 'N',
                'Outcome': '',
                'Location': '',
                'Month': '0',
                'SeasonSegment': '',
                'DateFrom': '',
                'DateTo': '',
                'OpponentTeamID': '1610612761',
                'VsDivision': '',
                'VsConference': '',
                'GameSegment': '',
                'Period': '0'
            }
            
            time.sleep(1)  # Rate limiting
            response2 = requests.get(stats_url, params=stats_params, headers=get_nba_headers(), timeout=10)
            print(f"Status: {response2.status_code}")
            
            if response2.status_code == 200:
                stats_data = response2.json()
                if 'resultSets' in stats_data and len(stats_data['resultSets']) > 0:
                    stat_headers = stats_data['resultSets'][0]['headers']
                    stat_rows = stats_data['resultSets'][0]['rowSet']
                    
                    if stat_rows:
                        print(f"Found stats! Headers: {', '.join(stat_headers[:10])}")
                        row = stat_rows[0]
                        
                        gp_idx = stat_headers.index('GP')
                        pts_idx = stat_headers.index('PTS')
                        
                        print(f"Games played vs TOR: {row[gp_idx]}")
                        print(f"Total points vs TOR: {row[pts_idx]}")
                        print(f"PPG vs TOR: {row[pts_idx]/row[gp_idx]:.1f}")
                    else:
                        print("No stats data in rows")
                else:
                    print("No resultSets in response")
            else:
                print(f"Error response: {response2.text[:200]}")
                
print("\n" + "=" * 80)
print("API test complete!")



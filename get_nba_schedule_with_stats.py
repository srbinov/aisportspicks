import requests
from datetime import datetime, timedelta
import json
import time

# Team name to NBA.com team ID mapping
TEAM_INFO = {
    'Atlanta Hawks': {'abbr': 'ATL', 'id': '1610612737'},
    'Boston Celtics': {'abbr': 'BOS', 'id': '1610612738'},
    'Brooklyn Nets': {'abbr': 'BKN', 'id': '1610612751'},
    'Charlotte Hornets': {'abbr': 'CHA', 'id': '1610612766'},
    'Chicago Bulls': {'abbr': 'CHI', 'id': '1610612741'},
    'Cleveland Cavaliers': {'abbr': 'CLE', 'id': '1610612739'},
    'Dallas Mavericks': {'abbr': 'DAL', 'id': '1610612742'},
    'Denver Nuggets': {'abbr': 'DEN', 'id': '1610612743'},
    'Detroit Pistons': {'abbr': 'DET', 'id': '1610612765'},
    'Golden State Warriors': {'abbr': 'GSW', 'id': '1610612744'},
    'Houston Rockets': {'abbr': 'HOU', 'id': '1610612745'},
    'Indiana Pacers': {'abbr': 'IND', 'id': '1610612754'},
    'LA Clippers': {'abbr': 'LAC', 'id': '1610612746'},
    'Los Angeles Lakers': {'abbr': 'LAL', 'id': '1610612747'},
    'Memphis Grizzlies': {'abbr': 'MEM', 'id': '1610612763'},
    'Miami Heat': {'abbr': 'MIA', 'id': '1610612748'},
    'Milwaukee Bucks': {'abbr': 'MIL', 'id': '1610612749'},
    'Minnesota Timberwolves': {'abbr': 'MIN', 'id': '1610612750'},
    'New Orleans Pelicans': {'abbr': 'NOP', 'id': '1610612740'},
    'New York Knicks': {'abbr': 'NYK', 'id': '1610612752'},
    'Oklahoma City Thunder': {'abbr': 'OKC', 'id': '1610612760'},
    'Orlando Magic': {'abbr': 'ORL', 'id': '1610612753'},
    'Philadelphia 76ers': {'abbr': 'PHI', 'id': '1610612755'},
    'Phoenix Suns': {'abbr': 'PHX', 'id': '1610612756'},
    'Portland Trail Blazers': {'abbr': 'POR', 'id': '1610612757'},
    'Sacramento Kings': {'abbr': 'SAC', 'id': '1610612758'},
    'San Antonio Spurs': {'abbr': 'SAS', 'id': '1610612759'},
    'Toronto Raptors': {'abbr': 'TOR', 'id': '1610612761'},
    'Utah Jazz': {'abbr': 'UTA', 'id': '1610612762'},
    'Washington Wizards': {'abbr': 'WAS', 'id': '1610612764'}
}

def get_nba_headers():
    """Get headers for NBA.com API requests."""
    return {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Referer': 'https://www.nba.com/',
        'Origin': 'https://www.nba.com',
        'x-nba-stats-origin': 'stats',
        'x-nba-stats-token': 'true'
    }

def get_nba_schedule(days=3):
    """Fetch NBA game schedules for the next specified number of days."""
    if days == 1:
        print(f"Fetching NBA schedule for TODAY...\n")
    else:
        print(f"Fetching NBA schedule for the next {days} days...\n")
    
    games = []
    
    for day_offset in range(days):
        target_date = datetime.now() + timedelta(days=day_offset)
        date_str = target_date.strftime('%Y-%m-%d')
        
        try:
            espn_url = f"http://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
            params = {'dates': target_date.strftime('%Y%m%d')}
            
            response = requests.get(espn_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'events' in data and len(data['events']) > 0:
                    for event in data['events']:
                        home_team = event['competitions'][0]['competitors'][0]['team']['displayName']
                        away_team = event['competitions'][0]['competitors'][1]['team']['displayName']
                        
                        if home_team in TEAM_INFO and away_team in TEAM_INFO:
                            game_info = {
                                'date': date_str,
                                'time': event.get('date', ''),
                                'status': event.get('status', {}).get('type', {}).get('description', 'Scheduled'),
                                'home_team': home_team,
                                'away_team': away_team,
                                'home_team_id': TEAM_INFO[home_team]['id'],
                                'away_team_id': TEAM_INFO[away_team]['id'],
                                'venue': event['competitions'][0].get('venue', {}).get('fullName', 'N/A')
                            }
                            games.append(game_info)
                            
        except Exception as e:
            print(f"Error fetching schedule for {date_str}: {str(e)}")
            continue
    
    return games

def get_team_roster(team_id, team_name):
    """Get the roster for a specific team using NBA.com API."""
    try:
        # NBA.com commonteamroster endpoint
        url = "https://stats.nba.com/stats/commonteamroster"
        params = {
            'Season': '2024-25',
            'TeamID': team_id
        }
        
        response = requests.get(url, params=params, headers=get_nba_headers(), timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            players = []
            
            if 'resultSets' in data and len(data['resultSets']) > 0:
                headers = data['resultSets'][0]['headers']
                rows = data['resultSets'][0]['rowSet']
                
                # Find column indices
                player_id_idx = headers.index('PLAYER_ID') if 'PLAYER_ID' in headers else 0
                player_name_idx = headers.index('PLAYER') if 'PLAYER' in headers else 1
                jersey_idx = headers.index('NUM') if 'NUM' in headers else 3
                position_idx = headers.index('POSITION') if 'POSITION' in headers else 4
                
                for row in rows:
                    player_info = {
                        'id': str(row[player_id_idx]),
                        'name': row[player_name_idx],
                        'position': row[position_idx] if position_idx < len(row) else 'N/A',
                        'jersey': row[jersey_idx] if jersey_idx < len(row) else 'N/A'
                    }
                    players.append(player_info)
            
            return players
        else:
            print(f"    Warning: Could not fetch roster (status {response.status_code})")
            return []
            
    except Exception as e:
        print(f"    Error fetching roster for {team_name}: {str(e)}")
        return []

def get_player_vs_team_stats(player_id, player_name, opponent_team_name):
    """Get player's stats against a specific team over the last 5 seasons using NBA.com API."""
    
    # Last 5 seasons
    seasons = ['2024-25', '2023-24', '2022-23', '2021-22', '2020-21', '2019-20']
    
    # Aggregate totals across all seasons
    total_games = 0
    total_fgm = 0
    total_fga = 0
    total_fg3m = 0
    total_fg3a = 0
    total_ftm = 0
    total_oreb = 0
    total_dreb = 0
    total_ast = 0
    
    try:
        for season in seasons:
            url = "https://stats.nba.com/stats/playerdashboardbyopponent"
            params = {
                'PlayerID': player_id,
                'Season': season,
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
            
            response = requests.get(url, params=params, headers=get_nba_headers(), timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Find the OpponentPlayerDashboard result set
                opponent_stats = None
                if 'resultSets' in data:
                    for rs in data['resultSets']:
                        if rs['name'] == 'OpponentPlayerDashboard':
                            opponent_stats = rs
                            break
                
                if opponent_stats:
                    headers = opponent_stats['headers']
                    rows = opponent_stats['rowSet']
                    
                    # Find the row for the specific opponent
                    for row in rows:
                        group_value_idx = headers.index('GROUP_VALUE') if 'GROUP_VALUE' in headers else 1
                        if row[group_value_idx] == opponent_team_name:
                            # Found the opponent row for this season
                            gp_idx = headers.index('GP')
                            fgm_idx = headers.index('FGM')
                            fga_idx = headers.index('FGA')
                            fg3m_idx = headers.index('FG3M')
                            fg3a_idx = headers.index('FG3A')
                            ftm_idx = headers.index('FTM')
                            oreb_idx = headers.index('OREB')
                            dreb_idx = headers.index('DREB')
                            ast_idx = headers.index('AST')
                            
                            # Add to totals
                            total_games += row[gp_idx] if row[gp_idx] else 0
                            total_fgm += row[fgm_idx] if row[fgm_idx] else 0
                            total_fga += row[fga_idx] if row[fga_idx] else 0
                            total_fg3m += row[fg3m_idx] if row[fg3m_idx] else 0
                            total_fg3a += row[fg3a_idx] if row[fg3a_idx] else 0
                            total_ftm += row[ftm_idx] if row[ftm_idx] else 0
                            total_oreb += row[oreb_idx] if row[oreb_idx] else 0
                            total_dreb += row[dreb_idx] if row[dreb_idx] else 0
                            total_ast += row[ast_idx] if row[ast_idx] else 0
                            break
            
            # Small delay between season requests
            time.sleep(0.3)
        
        # Calculate aggregated stats
        if total_games > 0:
            total_pts = (total_fgm * 2) + total_fg3m + total_ftm
            total_reb = total_oreb + total_dreb
            
            return {
                'player_name': player_name,
                'games_played': total_games,
                'points_per_game': round(total_pts / total_games, 1),
                'rebounds_per_game': round(total_reb / total_games, 1),
                'assists_per_game': round(total_ast / total_games, 1),
                'field_goal_pct': round((total_fgm / total_fga) * 100, 1) if total_fga > 0 else 0.0,
                'three_point_pct': round((total_fg3m / total_fg3a) * 100, 1) if total_fg3a > 0 else 0.0
            }
        
        # Return empty stats if no data found
        return {
            'player_name': player_name,
            'games_played': 0,
            'points_per_game': 0.0,
            'rebounds_per_game': 0.0,
            'assists_per_game': 0.0,
            'field_goal_pct': 0.0,
            'three_point_pct': 0.0
        }
        
    except Exception as e:
        return {
            'player_name': player_name,
            'games_played': 0,
            'points_per_game': 0.0,
            'rebounds_per_game': 0.0,
            'assists_per_game': 0.0,
            'field_goal_pct': 0.0,
            'three_point_pct': 0.0,
            'error': str(e)
        }

def get_game_matchup_stats(game):
    """Get all player stats for a specific game matchup."""
    print(f"\nFetching stats for: {game['away_team']} @ {game['home_team']}")
    
    matchup_data = {
        'game_info': game,
        'away_team_players': [],
        'home_team_players': []
    }
    
    # Get rosters
    print(f"  Getting {game['away_team']} roster...")
    away_roster = get_team_roster(game['away_team_id'], game['away_team'])
    time.sleep(0.6)  # NBA API rate limiting
    
    print(f"  Getting {game['home_team']} roster...")
    home_roster = get_team_roster(game['home_team_id'], game['home_team'])
    time.sleep(0.6)
    
    if not away_roster or not home_roster:
        print(f"  Warning: Could not fetch complete rosters for this matchup")
        return matchup_data
    
    print(f"  Found {len(away_roster)} players for {game['away_team']}")
    print(f"  Found {len(home_roster)} players for {game['home_team']}")
    
    # Get stats for away team players
    print(f"  Fetching last 5 seasons stats vs {game['home_team']} for {game['away_team']} players...")
    for i, player in enumerate(away_roster):
        if player['id']:
            stats = get_player_vs_team_stats(
                player['id'],
                player['name'],
                game['home_team']  # Pass team name, not ID
            )
            stats['position'] = player['position']
            stats['jersey'] = player['jersey']
            matchup_data['away_team_players'].append(stats)
            
            if (i + 1) % 3 == 0:
                print(f"    Processed {i + 1}/{len(away_roster)} players...")
            # No additional sleep here since we have 0.3s per season in the function
    
    # Get stats for home team players
    print(f"  Fetching last 5 seasons stats vs {game['away_team']} for {game['home_team']} players...")
    for i, player in enumerate(home_roster):
        if player['id']:
            stats = get_player_vs_team_stats(
                player['id'],
                player['name'],
                game['away_team']  # Pass team name, not ID
            )
            stats['position'] = player['position']
            stats['jersey'] = player['jersey']
            matchup_data['home_team_players'].append(stats)
            
            if (i + 1) % 3 == 0:
                print(f"    Processed {i + 1}/{len(home_roster)} players...")
            # No additional sleep here since we have 0.3s per season in the function
    
    return matchup_data

def display_matchup_stats(matchup_data):
    """Display matchup stats in a readable format."""
    game = matchup_data['game_info']
    
    print("\n" + "=" * 100)
    date_obj = datetime.strptime(game['date'], '%Y-%m-%d')
    print(f"{game['away_team']} @ {game['home_team']}")
    print(f"{date_obj.strftime('%A, %B %d, %Y')} | {game['venue']}")
    print("=" * 100)
    
    # Away team stats
    print(f"\n{game['away_team']} - Last 5 Seasons vs {game['home_team']}:")
    print("-" * 100)
    print(f"{'Player':<25} {'Pos':<5} {'#':<4} {'GP':<5} {'PPG':<7} {'RPG':<7} {'APG':<7} {'FG%':<7} {'3P%':<7}")
    print("-" * 100)
    
    for player in matchup_data['away_team_players']:
        if player['games_played'] > 0:  # Only show players with games vs opponent
            print(f"{player['player_name']:<25} "
                  f"{player['position']:<5} "
                  f"{str(player['jersey']):<4} "
                  f"{player['games_played']:<5} "
                  f"{player['points_per_game']:<7.1f} "
                  f"{player['rebounds_per_game']:<7.1f} "
                  f"{player['assists_per_game']:<7.1f} "
                  f"{player['field_goal_pct']:<7.1f} "
                  f"{player['three_point_pct']:<7.1f}")
    
    # Home team stats
    print(f"\n{game['home_team']} - Last 5 Seasons vs {game['away_team']}:")
    print("-" * 100)
    print(f"{'Player':<25} {'Pos':<5} {'#':<4} {'GP':<5} {'PPG':<7} {'RPG':<7} {'APG':<7} {'FG%':<7} {'3P%':<7}")
    print("-" * 100)
    
    for player in matchup_data['home_team_players']:
        if player['games_played'] > 0:  # Only show players with games vs opponent
            print(f"{player['player_name']:<25} "
                  f"{player['position']:<5} "
                  f"{str(player['jersey']):<4} "
                  f"{player['games_played']:<5} "
                  f"{player['points_per_game']:<7.1f} "
                  f"{player['rebounds_per_game']:<7.1f} "
                  f"{player['assists_per_game']:<7.1f} "
                  f"{player['field_goal_pct']:<7.1f} "
                  f"{player['three_point_pct']:<7.1f}")

def save_full_data(all_matchups, filename='nba_schedule_with_stats.json'):
    """Save all matchup data to JSON file."""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(all_matchups, f, indent=2, ensure_ascii=False)
    print(f"\n  Data saved to {filename}")

if __name__ == "__main__":
    print("NBA SCHEDULE & PLAYER MATCHUP STATS")
    print("=" * 100)
    
    # Fetch schedule for TODAY ONLY (October 9, 2025)
    games = get_nba_schedule(days=1)
    
    if not games:
        print("No NBA games scheduled for today.")
        exit()
    
    today = datetime.now().strftime('%A, %B %d, %Y')
    print(f"\nFound {len(games)} NBA games today ({today}).")
    print("\nNOTE: This will take a while due to API rate limiting.")
    print("The script fetches last 5 seasons stats for every player on both teams.")
    print("Each player requires 6 API calls (one per season + current).")
    print(f"Estimated time: ~{len(games) * 1} minutes per game\n")
    
    # Process each game
    all_matchups = []
    start_time = time.time()
    
    for i, game in enumerate(games, 1):
        print(f"\n{'='*100}")
        print(f"Processing Game {i}/{len(games)}")
        print(f"{'='*100}")
        
        try:
            matchup_data = get_game_matchup_stats(game)
            all_matchups.append(matchup_data)
            
            # Display the stats
            display_matchup_stats(matchup_data)
            
            # Save progress after each game
            save_full_data(all_matchups, 'nba_schedule_with_stats.json')
            
            elapsed = (time.time() - start_time) / 60
            estimated_remaining = (elapsed / i) * (len(games) - i)
            print(f"\n  Progress: {i}/{len(games)} games | Elapsed: {elapsed:.1f}min | Est. remaining: {estimated_remaining:.1f}min")
            
            if i < len(games):
                time.sleep(1)
                
        except Exception as e:
            print(f"  ERROR processing game: {str(e)}")
            continue
    
    print("\n" + "=" * 100)
    print("ALL GAMES PROCESSED!")
    print("=" * 100)
    print(f"\nTotal games processed: {len(all_matchups)}")
    print(f"Total time: {(time.time() - start_time) / 60:.1f} minutes")
    print(f"Data saved to: nba_schedule_with_stats.json")

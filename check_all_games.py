#!/usr/bin/env python3
"""
Check all games scheduled for today and their odds availability
"""

import requests
import json
from datetime import datetime

def check_espn_schedule():
    """Check ESPN schedule for today's games."""
    try:
        today = datetime.now().strftime('%Y%m%d')
        url = f"http://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
        params = {'dates': today}
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            games = []
            
            if 'events' in data and len(data['events']) > 0:
                print(f"ESPN shows {len(data['events'])} games today:")
                for i, event in enumerate(data['events'], 1):
                    home_team = event['competitions'][0]['competitors'][0]['team']['displayName']
                    away_team = event['competitions'][0]['competitors'][1]['team']['displayName']
                    game_time = event['date']
                    
                    game = {
                        'game_id': event.get('id', ''),
                        'home_team': home_team,
                        'away_team': away_team,
                        'game_time': game_time
                    }
                    games.append(game)
                    
                    print(f"  {i}. {away_team} @ {home_team}")
                    print(f"     Game ID: {game['game_id']}")
                    print(f"     Time: {game_time}")
                    print()
            else:
                print("No games found on ESPN for today")
            
            return games
        else:
            print(f"Error fetching ESPN schedule: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"Error checking ESPN schedule: {e}")
        return []

def check_odds_api():
    """Check The Odds API for available games."""
    try:
        api_key = 'ef07aa01aee4bd21a6f36a933729d6dc'
        url = f"https://api.the-odds-api.com/v4/sports/basketball_nba/events"
        params = {
            'apiKey': api_key,
            'regions': 'us',
            'markets': 'h2h,spreads,totals,player_points,player_rebounds,player_assists',
            'oddsFormat': 'american'
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"The Odds API shows {len(data)} games with odds:")
            
            for i, event in enumerate(data, 1):
                home_team = event['home_team']
                away_team = event['away_team']
                commence_time = event['commence_time']
                event_id = event['id']
                
                print(f"  {i}. {away_team} @ {home_team}")
                print(f"     Event ID: {event_id}")
                print(f"     Time: {commence_time}")
                print()
            
            return data
        else:
            print(f"Error fetching odds: {response.status_code}")
            print(f"Response: {response.text}")
            return []
            
    except Exception as e:
        print(f"Error checking odds API: {e}")
        return []

def main():
    print("=" * 80)
    print("CHECKING ALL GAMES FOR OCTOBER 23, 2025")
    print("=" * 80)
    print()
    
    # Check ESPN schedule
    print("1. ESPN SCHEDULE CHECK:")
    print("-" * 40)
    espn_games = check_espn_schedule()
    
    print()
    print("2. THE ODDS API CHECK:")
    print("-" * 40)
    odds_games = check_odds_api()
    
    print()
    print("3. COMPARISON:")
    print("-" * 40)
    
    if espn_games and odds_games:
        print(f"ESPN shows {len(espn_games)} games")
        print(f"Odds API shows {len(odds_games)} games with odds")
        
        # Check which games have odds
        espn_teams = set()
        for game in espn_games:
            espn_teams.add((game['away_team'], game['home_team']))
        
        odds_teams = set()
        for game in odds_games:
            odds_teams.add((game['away_team'], game['home_team']))
        
        print()
        print("Games with odds available:")
        for game in odds_games:
            print(f"  ✓ {game['away_team']} @ {game['home_team']}")
        
        print()
        print("Games without odds:")
        for game in espn_games:
            game_tuple = (game['away_team'], game['home_team'])
            if game_tuple not in odds_teams:
                print(f"  ✗ {game['away_team']} @ {game['home_team']}")
    
    print()
    print("=" * 80)

if __name__ == "__main__":
    main()

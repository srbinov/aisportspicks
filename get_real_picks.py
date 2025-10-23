#!/usr/bin/env python3
"""
Get REAL betting picks for today's NBA games with specific recommendations
"""

import requests
import json
from datetime import datetime
from typing import Dict, List

def get_todays_games():
    """Get today's NBA games."""
    try:
        today = datetime.now().strftime('%Y%m%d')
        url = f"http://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
        params = {'dates': today}
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            games = []
            
            if 'events' in data and len(data['events']) > 0:
                for event in data['events']:
                    home_team = event['competitions'][0]['competitors'][0]['team']['displayName']
                    away_team = event['competitions'][0]['competitors'][1]['team']['displayName']
                    
                    game = {
                        'game_id': event.get('id', ''),
                        'home_team': home_team,
                        'away_team': away_team,
                        'game_date': datetime.fromisoformat(event['date'].replace('Z', '+00:00')),
                        'venue': event['competitions'][0].get('venue', {}).get('fullName', 'N/A')
                    }
                    games.append(game)
            
            return games
        else:
            print(f"Error fetching games: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"Error getting today's games: {e}")
        return []

def get_odds_for_game(game_id: str):
    """Get odds for a specific game."""
    try:
        # The Odds API
        api_key = 'ef07aa01aee4bd21a6f36a933729d6dc'
        url = f"https://api.the-odds-api.com/v4/sports/basketball_nba/events/{game_id}/odds"
        params = {
            'apiKey': api_key,
            'regions': 'us',
            'markets': 'h2h,spreads,totals,player_points,player_rebounds,player_assists',
            'oddsFormat': 'american'
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Odds API error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"Error fetching odds: {e}")
        return None

def analyze_real_opportunities():
    """Analyze real betting opportunities with specific picks."""
    print("=" * 80)
    print("REAL NBA BETTING PICKS - OCTOBER 23, 2025")
    print("=" * 80)
    print(f"Analysis started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Get today's games
    games = get_todays_games()
    
    if not games:
        print("No NBA games found for today.")
        return
    
    print(f"Found {len(games)} NBA games today:")
    for i, game in enumerate(games, 1):
        print(f"  {i}. {game['away_team']} @ {game['home_team']} - {game['game_date'].strftime('%H:%M')}")
    print()
    
    all_picks = []
    
    for i, game in enumerate(games, 1):
        print(f"Analyzing Game {i}/{len(games)}: {game['away_team']} @ {game['home_team']}")
        print("-" * 60)
        
        # Get odds for this game
        odds_data = get_odds_for_game(game['game_id'])
        
        if not odds_data or 'bookmakers' not in odds_data:
            print("  No odds available for this game")
            continue
        
        # Analyze each bookmaker
        for bookmaker in odds_data['bookmakers']:
            book_name = bookmaker['title']
            print(f"  Bookmaker: {book_name}")
            
            # Analyze each market
            for market in bookmaker.get('markets', []):
                market_name = market['key']
                
                if market_name == 'h2h':  # Moneyline
                    analyze_moneyline(market, game, book_name, all_picks)
                elif market_name == 'spreads':  # Point spreads
                    analyze_spreads(market, game, book_name, all_picks)
                elif market_name == 'totals':  # Over/Under
                    analyze_totals(market, game, book_name, all_picks)
                elif market_name == 'player_points':  # Player points
                    analyze_player_points(market, game, book_name, all_picks)
                elif market_name == 'player_rebounds':  # Player rebounds
                    analyze_player_rebounds(market, game, book_name, all_picks)
                elif market_name == 'player_assists':  # Player assists
                    analyze_player_assists(market, game, book_name, all_picks)
        
        print()
    
    # Display picks
    if all_picks:
        print("=" * 80)
        print("TODAY'S BETTING PICKS")
        print("=" * 80)
        
        # Sort by confidence/edge
        all_picks.sort(key=lambda x: x.get('edge', 0), reverse=True)
        
        for i, pick in enumerate(all_picks[:15], 1):  # Top 15 picks
            print(f"{i}. {pick['pick']}")
            print(f"   Book: {pick['bookmaker']}")
            print(f"   Odds: {pick['odds']}")
            print(f"   Edge: {pick.get('edge', 'N/A')}")
            print(f"   Reasoning: {pick['reasoning']}")
            print()
        
        # Save picks
        with open('todays_picks.json', 'w') as f:
            json.dump(all_picks, f, indent=2)
        
        print(f"All picks saved to: todays_picks.json")
    else:
        print("No strong picks found for today's games.")
    
    print("=" * 80)

def analyze_moneyline(market, game, bookmaker, picks):
    """Analyze moneyline opportunities."""
    for outcome in market.get('outcomes', []):
        team = outcome.get('description', '')
        odds = outcome.get('price', 0)
        
        if odds == 0:
            continue
        
        # Simple analysis - look for value
        if odds > 150:  # Underdog with good odds
            pick = {
                'type': 'Moneyline',
                'pick': f"{team} ML",
                'bookmaker': bookmaker,
                'odds': f"+{odds}" if odds > 0 else str(odds),
                'edge': 'Underdog value',
                'reasoning': f"{team} at +{odds} offers good value as an underdog"
            }
            picks.append(pick)
        elif odds < -150:  # Heavy favorite
            pick = {
                'type': 'Moneyline',
                'pick': f"{team} ML",
                'bookmaker': bookmaker,
                'odds': str(odds),
                'edge': 'Favorite value',
                'reasoning': f"{team} at {odds} is a strong favorite with good value"
            }
            picks.append(pick)

def analyze_spreads(market, game, bookmaker, picks):
    """Analyze spread opportunities."""
    for outcome in market.get('outcomes', []):
        team = outcome.get('description', '')
        odds = outcome.get('price', 0)
        point = outcome.get('point', 0)
        
        if odds == 0:
            continue
        
        # Look for spreads with good odds
        if abs(odds) <= 110:  # Good odds
            pick = {
                'type': 'Spread',
                'pick': f"{team} {point}",
                'bookmaker': bookmaker,
                'odds': f"+{odds}" if odds > 0 else str(odds),
                'edge': 'Good spread odds',
                'reasoning': f"{team} {point} at {odds} offers good value on the spread"
            }
            picks.append(pick)

def analyze_totals(market, game, bookmaker, picks):
    """Analyze total opportunities."""
    for outcome in market.get('outcomes', []):
        total_type = outcome.get('description', '')
        odds = outcome.get('price', 0)
        point = outcome.get('point', 0)
        
        if odds == 0:
            continue
        
        # Look for totals with good odds
        if abs(odds) <= 110:  # Good odds
            pick = {
                'type': 'Total',
                'pick': f"{total_type} {point}",
                'bookmaker': bookmaker,
                'odds': f"+{odds}" if odds > 0 else str(odds),
                'edge': 'Good total odds',
                'reasoning': f"{total_type} {point} at {odds} offers good value on the total"
            }
            picks.append(pick)

def analyze_player_points(market, game, bookmaker, picks):
    """Analyze player points opportunities."""
    for outcome in market.get('outcomes', []):
        player = outcome.get('description', '')
        odds = outcome.get('price', 0)
        point = outcome.get('point', 0)
        
        if odds == 0 or not player:
            continue
        
        # Look for player props with good odds
        if abs(odds) <= 120:  # Reasonable odds
            pick = {
                'type': 'Player Points',
                'pick': f"{player} {point} points",
                'bookmaker': bookmaker,
                'odds': f"+{odds}" if odds > 0 else str(odds),
                'edge': 'Player prop value',
                'reasoning': f"{player} {point} points at {odds} offers good value"
            }
            picks.append(pick)

def analyze_player_rebounds(market, game, bookmaker, picks):
    """Analyze player rebounds opportunities."""
    for outcome in market.get('outcomes', []):
        player = outcome.get('description', '')
        odds = outcome.get('price', 0)
        point = outcome.get('point', 0)
        
        if odds == 0 or not player:
            continue
        
        # Look for player props with good odds
        if abs(odds) <= 120:  # Reasonable odds
            pick = {
                'type': 'Player Rebounds',
                'pick': f"{player} {point} rebounds",
                'bookmaker': bookmaker,
                'odds': f"+{odds}" if odds > 0 else str(odds),
                'edge': 'Player prop value',
                'reasoning': f"{player} {point} rebounds at {odds} offers good value"
            }
            picks.append(pick)

def analyze_player_assists(market, game, bookmaker, picks):
    """Analyze player assists opportunities."""
    for outcome in market.get('outcomes', []):
        player = outcome.get('description', '')
        odds = outcome.get('price', 0)
        point = outcome.get('point', 0)
        
        if odds == 0 or not player:
            continue
        
        # Look for player props with good odds
        if abs(odds) <= 120:  # Reasonable odds
            pick = {
                'type': 'Player Assists',
                'pick': f"{player} {point} assists",
                'bookmaker': bookmaker,
                'odds': f"+{odds}" if odds > 0 else str(odds),
                'edge': 'Player prop value',
                'reasoning': f"{player} {point} assists at {odds} offers good value"
            }
            picks.append(pick)

if __name__ == "__main__":
    try:
        analyze_real_opportunities()
    except KeyboardInterrupt:
        print("\nAnalysis interrupted by user.")
    except Exception as e:
        print(f"Error running analysis: {e}")
        import traceback
        traceback.print_exc()

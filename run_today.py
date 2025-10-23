#!/usr/bin/env python3
"""
Simple script to run the betting system for today's NBA games
"""

import sys
from datetime import datetime
import requests
import json

# Import our components
from odds_aggregator import OddsAggregator
from probability_models import ProbabilityCalculator, EdgeDetector
from models import MarketType, ModelProjection, GameInfo, TeamRating
from watchlist_system import WatchlistManager, WatchlistCriteria

def get_todays_games():
    """Get today's NBA games from ESPN API."""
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
                        'home_team_id': '1610612744',  # Placeholder
                        'away_team_id': '1610612747',  # Placeholder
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

def analyze_todays_games():
    """Analyze today's NBA games for betting opportunities."""
    print("=" * 80)
    print("NBA BETTING ANALYSIS - OCTOBER 23, 2025")
    print("=" * 80)
    print(f"Analysis started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Get today's games
    print("Fetching today's NBA games...")
    games = get_todays_games()
    
    if not games:
        print("No NBA games found for today.")
        return
    
    print(f"Found {len(games)} NBA games today:")
    for i, game in enumerate(games, 1):
        print(f"  {i}. {game['away_team']} @ {game['home_team']} - {game['game_date'].strftime('%H:%M')}")
    print()
    
    # Initialize components
    print("Initializing betting system components...")
    odds_aggregator = OddsAggregator()
    probability_calculator = ProbabilityCalculator()
    edge_detector = EdgeDetector(probability_calculator)
    
    # Setup watchlist criteria
    watchlist_criteria = WatchlistCriteria(
        min_edge_percentage=3.0,
        min_confidence_level=60.0,
        min_expected_value=0.05
    )
    watchlist_manager = WatchlistManager(watchlist_criteria)
    
    print("Components initialized successfully!")
    print()
    
    # Analyze each game
    all_opportunities = []
    
    for i, game in enumerate(games, 1):
        print(f"Analyzing Game {i}/{len(games)}: {game['away_team']} @ {game['home_team']}")
        print("-" * 60)
        
        try:
            # Get odds for this game
            odds_events = odds_aggregator.get_nba_events()
            game_odds = None
            
            for event in odds_events:
                if (event.get('home_team', '') == game['home_team'] and 
                    event.get('away_team', '') == game['away_team']):
                    game_odds = event
                    break
            
            if not game_odds:
                print("  No odds available for this game")
                continue
            
            # Get market odds
            market_odds = odds_aggregator.get_market_odds(game_odds['id'])
            
            if not market_odds:
                print("  No market odds found")
                continue
            
            print(f"  Found {len(market_odds)} betting markets")
            
            # Create sample team ratings (in production, these would come from your data)
            home_rating = TeamRating(
                team_id=game['home_team_id'],
                team_name=game['home_team'],
                elo_rating=1600.0,
                power_rating=110.5,
                offensive_rating=115.2,
                defensive_rating=108.7,
                pace=102.3,
                last_updated=datetime.now(),
                season="2024-25"
            )
            
            away_rating = TeamRating(
                team_id=game['away_team_id'],
                team_name=game['away_team'],
                elo_rating=1550.0,
                power_rating=108.2,
                offensive_rating=112.8,
                defensive_rating=110.5,
                pace=98.7,
                last_updated=datetime.now(),
                season="2024-25"
            )
            
            # Create game info
            game_info = GameInfo(
                game_id=game['game_id'],
                home_team=game['home_team'],
                away_team=game['away_team'],
                home_team_id=game['home_team_id'],
                away_team_id=game['away_team_id'],
                game_date=game['game_date'],
                venue=game['venue'],
                season="2024-25"
            )
            
            # Analyze each market
            game_opportunities = []
            
            for odds in market_odds:
                # Calculate model probability based on market type
                if odds.market_type == MarketType.MONEYLINE:
                    model_prob = probability_calculator.calculate_moneyline_probability(
                        game_info, home_rating, away_rating
                    )[0]  # Home team probability
                elif odds.market_type == MarketType.SPREAD:
                    model_prob = probability_calculator.calculate_spread_probability(
                        game_info, home_rating, away_rating, odds.line or -3.5
                    )
                elif odds.market_type == MarketType.TOTAL:
                    model_prob = probability_calculator.calculate_total_probability(
                        game_info, home_rating, away_rating, odds.line or 225.5
                    )
                else:
                    continue  # Skip player props for now
                
                # Detect edge
                projection = edge_detector.detect_edge(odds, model_prob)
                
                # Check if it meets our criteria
                if (abs(projection.edge_percentage) >= 3.0 and 
                    projection.confidence_level >= 60.0 and
                    projection.expected_value >= 0.05):
                    
                    game_opportunities.append({
                        'market': odds.market_type.value,
                        'edge': projection.edge_percentage,
                        'ev': projection.expected_value,
                        'confidence': projection.confidence_level,
                        'odds': odds.american_odds,
                        'line': odds.line,
                        'reasoning': projection.reasoning
                    })
            
            if game_opportunities:
                print(f"  Found {len(game_opportunities)} betting opportunities:")
                for opp in game_opportunities:
                    print(f"    {opp['market'].upper()}: {opp['edge']:+.1f}% edge, {opp['ev']:+.3f} EV, {opp['confidence']:.0f}% confidence")
                    print(f"      Odds: {opp['odds']}, Line: {opp['line']}")
                    print(f"      Reasoning: {opp['reasoning']}")
                    print()
                
                all_opportunities.extend(game_opportunities)
            else:
                print("  No strong betting opportunities found")
            
        except Exception as e:
            print(f"  Error analyzing game: {e}")
        
        print()
    
    # Summary
    print("=" * 80)
    print("TODAY'S BETTING OPPORTUNITIES SUMMARY")
    print("=" * 80)
    
    if all_opportunities:
        print(f"Total opportunities found: {len(all_opportunities)}")
        print()
        
        # Sort by expected value
        all_opportunities.sort(key=lambda x: x['ev'], reverse=True)
        
        print("TOP OPPORTUNITIES (by Expected Value):")
        print("-" * 60)
        
        for i, opp in enumerate(all_opportunities[:10], 1):
            print(f"{i}. {opp['market'].upper()}")
            print(f"   Edge: {opp['edge']:+.1f}% | EV: {opp['ev']:+.3f} | Confidence: {opp['confidence']:.0f}%")
            print(f"   Odds: {opp['odds']} | Line: {opp['line']}")
            print(f"   {opp['reasoning']}")
            print()
        
        # Save to file
        output_data = {
            'date': datetime.now().isoformat(),
            'games_analyzed': len(games),
            'opportunities_found': len(all_opportunities),
            'opportunities': all_opportunities
        }
        
        with open('todays_opportunities.json', 'w') as f:
            json.dump(output_data, f, indent=2)
        
        print(f"Results saved to: todays_opportunities.json")
        
    else:
        print("No betting opportunities found for today's games.")
        print("This could mean:")
        print("- Lines are efficient (no clear edges)")
        print("- Games haven't started yet (limited data)")
        print("- Need to adjust edge thresholds")
    
    print("=" * 80)
    print(f"Analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

if __name__ == "__main__":
    try:
        analyze_todays_games()
    except KeyboardInterrupt:
        print("\nAnalysis interrupted by user.")
    except Exception as e:
        print(f"Error running analysis: {e}")
        import traceback
        traceback.print_exc()

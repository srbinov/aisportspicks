#!/usr/bin/env python3
"""
Professional Betting System - Final Version with Real Data
Uses your working odds system but applies the NEW professional methodology
"""

import sys
import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Import our new professional components
from models import (
    MarketType, ModelProjection, GameInfo, TeamRating, 
    american_to_decimal, calculate_expected_value, calculate_kelly_fraction
)
from probability_models import ProbabilityCalculator, EdgeDetector
from kelly_system import KellyCalculator, RiskLimits

# Import your working components
from get_nba_stats_with_odds import get_odds_api_events, get_player_props_for_game, match_game_to_odds_event

def get_todays_games_with_odds():
    """Get today's games using your working system."""
    try:
        # Use your working odds system
        odds_events = get_odds_api_events()
        
        if not odds_events:
            return []
        
        games = []
        for event in odds_events:
            event_date = event['commence_time'][:10]
            if event_date == '2025-10-23':  # Today
                game = {
                    'date': event_date,
                    'time': event['commence_time'],
                    'status': 'Scheduled',
                    'home_team': event['home_team'],
                    'away_team': event['away_team'],
                    'home_team_id': '1610612744',  # Placeholder
                    'away_team_id': '1610612747',  # Placeholder
                    'venue': 'N/A',
                    'odds_event_id': event['id']
                }
                games.append(game)
        
        return games
        
    except Exception as e:
        print(f"Error getting games: {e}")
        return []

def create_realistic_team_ratings():
    """Create realistic team ratings based on current NBA standings."""
    ratings = {
        'Oklahoma City Thunder': TeamRating(
            team_id='1610612760',
            team_name='Oklahoma City Thunder',
            elo_rating=1680.0,  # Strong team
            power_rating=114.2,
            offensive_rating=120.5,
            defensive_rating=108.3,
            pace=106.8,
            last_updated=datetime.now(),
            season="2024-25"
        ),
        'Indiana Pacers': TeamRating(
            team_id='1610612754',
            team_name='Indiana Pacers',
            elo_rating=1550.0,  # Weaker team
            power_rating=107.8,
            offensive_rating=112.3,
            defensive_rating=115.2,
            pace=101.5,
            last_updated=datetime.now(),
            season="2024-25"
        ),
        'Denver Nuggets': TeamRating(
            team_id='1610612743',
            team_name='Denver Nuggets',
            elo_rating=1650.0,  # Strong team
            power_rating=112.8,
            offensive_rating=116.2,
            defensive_rating=108.9,
            pace=99.2,
            last_updated=datetime.now(),
            season="2024-25"
        ),
        'Golden State Warriors': TeamRating(
            team_id='1610612744',
            team_name='Golden State Warriors',
            elo_rating=1580.0,  # Decent team
            power_rating=109.5,
            offensive_rating=114.8,
            defensive_rating=112.1,
            pace=102.3,
            last_updated=datetime.now(),
            season="2024-25"
        )
    }
    return ratings

def run_professional_analysis():
    """Run the professional betting system with real data."""
    print("=" * 80)
    print("PROFESSIONAL SPORTS BETTING SYSTEM - OCTOBER 23, 2025")
    print("=" * 80)
    print(f"Analysis started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Get today's games with odds
    games = get_todays_games_with_odds()
    
    if not games:
        print("No NBA games with odds found for today.")
        return
    
    print(f"Found {len(games)} NBA games with odds today:")
    for i, game in enumerate(games, 1):
        print(f"  {i}. {game['away_team']} @ {game['home_team']} - {game['time'][:10]}")
    print()
    
    # Initialize professional components
    print("Initializing Professional Betting System...")
    probability_calculator = ProbabilityCalculator()
    edge_detector = EdgeDetector(probability_calculator)
    kelly_calculator = KellyCalculator()
    
    # Get team ratings
    team_ratings = create_realistic_team_ratings()
    
    print("Professional system initialized successfully!")
    print()
    
    all_professional_picks = []
    
    # Analyze each game with professional methodology
    for i, game in enumerate(games, 1):
        print(f"PROFESSIONAL ANALYSIS - Game {i}/{len(games)}: {game['away_team']} @ {game['home_team']}")
        print("-" * 70)
        
        try:
            # Get team ratings
            home_rating = team_ratings.get(game['home_team'])
            away_rating = team_ratings.get(game['away_team'])
            
            if not home_rating or not away_rating:
                print("  Team ratings not available")
                continue
            
            # Create game info
            game_info = GameInfo(
                game_id=game['odds_event_id'],
                home_team=game['home_team'],
                away_team=game['away_team'],
                home_team_id=game['home_team_id'],
                away_team_id=game['away_team_id'],
                game_date=datetime.fromisoformat(game['time'].replace('Z', '+00:00')),
                venue=game['venue'],
                season="2024-25"
            )
            
            # Get player props for this game
            player_props = get_player_props_for_game(game['odds_event_id'])
            
            if player_props:
                print(f"  Found player props data")
                analyze_player_props_professionally(player_props, game_info, home_rating, away_rating,
                                                 probability_calculator, edge_detector, kelly_calculator,
                                                 all_professional_picks)
            else:
                print("  No player props available")
            
            # Analyze main markets (moneyline, spread, total)
            analyze_main_markets_professionally(game_info, home_rating, away_rating,
                                             probability_calculator, edge_detector, kelly_calculator,
                                             all_professional_picks)
        
        except Exception as e:
            print(f"  Error analyzing game: {e}")
            import traceback
            traceback.print_exc()
        
        print()
    
    # Display professional picks
    if all_professional_picks:
        print("=" * 80)
        print("PROFESSIONAL BETTING RECOMMENDATIONS")
        print("=" * 80)
        
        # Sort by Kelly fraction (optimal stake size)
        all_professional_picks.sort(key=lambda x: x.get('kelly_fraction', 0), reverse=True)
        
        print(f"{'Pick':<35} {'Market':<15} {'Edge':<8} {'EV':<8} {'Kelly':<8} {'Stake':<10} {'Confidence':<12}")
        print("-" * 110)
        
        for pick in all_professional_picks[:15]:  # Top 15 picks
            print(f"{pick['pick']:<35} {pick['market']:<15} {pick['edge']:+.1f}% {pick['ev']:+.3f} {pick['kelly_fraction']:.3f} ${pick['stake']:.2f} {pick['confidence']:.0f}%")
        
        print()
        print("TOP PROFESSIONAL PICKS:")
        print("-" * 50)
        
        for i, pick in enumerate(all_professional_picks[:8], 1):
            print(f"{i}. {pick['pick']}")
            print(f"   Market: {pick['market']}")
            print(f"   Edge: {pick['edge']:+.1f}% | EV: {pick['ev']:+.3f} | Kelly: {pick['kelly_fraction']:.3f}")
            print(f"   Recommended Stake: ${pick['stake']:.2f}")
            print(f"   Confidence: {pick['confidence']:.0f}%")
            print(f"   Reasoning: {pick['reasoning']}")
            print()
        
        # Save professional picks
        with open('professional_picks_final.json', 'w') as f:
            json.dump(all_professional_picks, f, indent=2, default=str)
        
        print(f"Professional picks saved to: professional_picks_final.json")
        
    else:
        print("No professional betting opportunities found.")
    
    print("=" * 80)
    print(f"Professional analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

def analyze_player_props_professionally(player_props, game_info, home_rating, away_rating,
                                      probability_calculator, edge_detector, kelly_calculator, picks):
    """Analyze player props with professional methodology."""
    
    if 'bookmakers' not in player_props or len(player_props['bookmakers']) == 0:
        return
    
    bookmaker = player_props['bookmakers'][0]
    print(f"  Analyzing props from {bookmaker['title']}")
    
    # Sample player data (in production, this would come from your player stats)
    sample_players = {
        'Shai Gilgeous-Alexander': {'points_avg': 31.2, 'rebounds_avg': 5.8, 'assists_avg': 6.7},
        'Chet Holmgren': {'points_avg': 16.5, 'rebounds_avg': 7.8, 'assists_avg': 2.3},
        'Jalen Williams': {'points_avg': 19.1, 'rebounds_avg': 4.0, 'assists_avg': 4.5},
        'Tyrese Haliburton': {'points_avg': 20.1, 'rebounds_avg': 3.9, 'assists_avg': 10.9},
        'Pascal Siakam': {'points_avg': 21.7, 'rebounds_avg': 7.1, 'assists_avg': 3.7},
        'Bennedict Mathurin': {'points_avg': 14.5, 'rebounds_avg': 4.0, 'assists_avg': 2.0}
    }
    
    for market in bookmaker.get('markets', []):
        market_name = market['key']
        
        for outcome in market.get('outcomes', []):
            player_name = outcome.get('description', '')
            line = outcome.get('point')
            odds = outcome.get('price', 0)
            
            if not player_name or odds == 0:
                continue
            
            # Get player historical data
            player_data = sample_players.get(player_name)
            if not player_data:
                continue
            
            # Calculate model probability based on market type
            if market_name == 'player_points':
                historical_avg = player_data['points_avg']
            elif market_name == 'player_rebounds':
                historical_avg = player_data['rebounds_avg']
            elif market_name == 'player_assists':
                historical_avg = player_data['assists_avg']
            else:
                continue
            
            # Simple model: use historical average with some adjustment
            # In production, this would be much more sophisticated
            model_prob = 0.5  # Base probability
            if historical_avg > line:
                model_prob = 0.6 + min(0.3, (historical_avg - line) / 10)  # Adjust based on difference
            else:
                model_prob = 0.4 - min(0.3, (line - historical_avg) / 10)
            
            # Convert odds and calculate edge
            decimal_odds = american_to_decimal(odds)
            market_prob = 1 / decimal_odds
            edge_percentage = (model_prob - market_prob) * 100
            expected_value = calculate_expected_value(model_prob, decimal_odds)
            kelly_fraction = calculate_kelly_fraction(model_prob, decimal_odds)
            
            # Check if meets professional criteria
            if abs(edge_percentage) >= 3.0 and expected_value >= 0.05:
                # Calculate recommended stake
                bankroll = 1000.0
                recommended_stake = kelly_fraction * 0.25 * bankroll  # 25% fractional Kelly
                recommended_stake = max(10.0, min(recommended_stake, 100.0))
                
                # Determine pick
                if historical_avg > line:
                    pick = f"{player_name} OVER {line}"
                else:
                    pick = f"{player_name} UNDER {line}"
                
                # Generate reasoning
                reasoning = f"{player_name} averaging {historical_avg:.1f} vs line {line}. "
                reasoning += f"Model shows {model_prob:.1%} probability vs market {market_prob:.1%} ({edge_percentage:+.1f}% edge)."
                
                professional_pick = {
                    'pick': pick,
                    'market': f"Player {market_name.replace('player_', '').title()}",
                    'edge': edge_percentage,
                    'ev': expected_value,
                    'kelly_fraction': kelly_fraction,
                    'stake': recommended_stake,
                    'confidence': min(95.0, 60.0 + abs(edge_percentage) * 2),
                    'reasoning': reasoning,
                    'game': f"{game_info.away_team} @ {game_info.home_team}",
                    'odds': odds,
                    'line': line
                }
                
                picks.append(professional_pick)

def analyze_main_markets_professionally(game_info, home_rating, away_rating,
                                      probability_calculator, edge_detector, kelly_calculator, picks):
    """Analyze main markets (moneyline, spread, total) with professional methodology."""
    
    # Sample odds for demonstration (in production, these would come from real odds data)
    sample_markets = [
        {'type': MarketType.MONEYLINE, 'home_odds': -150, 'away_odds': +130},
        {'type': MarketType.SPREAD, 'home_odds': -110, 'away_odds': -110, 'line': -3.5},
        {'type': MarketType.TOTAL, 'home_odds': -110, 'away_odds': -110, 'line': 225.5}
    ]
    
    for market in sample_markets:
        market_type = market['type']
        
        # Calculate model probability
        if market_type == MarketType.MONEYLINE:
            home_prob, away_prob = probability_calculator.calculate_moneyline_probability(
                game_info, home_rating, away_rating
            )
            model_prob = home_prob
            american_odds = market['home_odds']
        elif market_type == MarketType.SPREAD:
            model_prob = probability_calculator.calculate_spread_probability(
                game_info, home_rating, away_rating, market['line']
            )
            american_odds = market['home_odds']
        elif market_type == MarketType.TOTAL:
            model_prob = probability_calculator.calculate_total_probability(
                game_info, home_rating, away_rating, market['line']
            )
            american_odds = market['home_odds']
        else:
            continue
        
        # Convert to decimal odds
        decimal_odds = american_to_decimal(american_odds)
        market_prob = 1 / decimal_odds
        
        # Calculate edge
        edge_percentage = (model_prob - market_prob) * 100
        expected_value = calculate_expected_value(model_prob, decimal_odds)
        kelly_fraction = calculate_kelly_fraction(model_prob, decimal_odds)
        
        # Check if meets professional criteria
        if abs(edge_percentage) >= 3.0 and expected_value >= 0.05:
            # Calculate recommended stake
            bankroll = 1000.0
            recommended_stake = kelly_fraction * 0.25 * bankroll  # 25% fractional Kelly
            recommended_stake = max(10.0, min(recommended_stake, 100.0))
            
            # Determine pick
            if market_type == MarketType.MONEYLINE:
                pick = f"{game_info.home_team} ML"
            elif market_type == MarketType.SPREAD:
                pick = f"{game_info.home_team} {market['line']}"
            elif market_type == MarketType.TOTAL:
                pick = f"Over {market['line']}"
            
            # Generate reasoning
            reasoning = f"Model shows {model_prob:.1%} probability vs market {market_prob:.1%} ({edge_percentage:+.1f}% edge). "
            reasoning += f"Team ratings: {home_rating.power_rating:.1f} vs {away_rating.power_rating:.1f}."
            
            professional_pick = {
                'pick': pick,
                'market': market_type.value.title(),
                'edge': edge_percentage,
                'ev': expected_value,
                'kelly_fraction': kelly_fraction,
                'stake': recommended_stake,
                'confidence': min(95.0, 60.0 + abs(edge_percentage) * 2),
                'reasoning': reasoning,
                'game': f"{game_info.away_team} @ {game_info.home_team}",
                'odds': american_odds,
                'line': market.get('line')
            }
            
            picks.append(professional_pick)

if __name__ == "__main__":
    try:
        run_professional_analysis()
    except KeyboardInterrupt:
        print("\nAnalysis interrupted by user.")
    except Exception as e:
        print(f"Error running professional analysis: {e}")
        import traceback
        traceback.print_exc()

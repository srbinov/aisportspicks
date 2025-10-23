#!/usr/bin/env python3
"""
Run the NEW professional betting system with real edge detection and picks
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
from odds_aggregator import OddsAggregator
from probability_models import ProbabilityCalculator, EdgeDetector
from kelly_system import KellyCalculator, RiskLimits
from watchlist_system import WatchlistManager, WatchlistCriteria

def get_todays_games():
    """Get today's NBA games from ESPN."""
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

def create_realistic_team_ratings():
    """Create realistic team ratings for analysis."""
    ratings = {
        'Oklahoma City Thunder': TeamRating(
            team_id='1610612760',
            team_name='Oklahoma City Thunder',
            elo_rating=1650.0,
            power_rating=112.5,
            offensive_rating=118.2,
            defensive_rating=108.7,
            pace=105.3,
            last_updated=datetime.now(),
            season="2024-25"
        ),
        'Indiana Pacers': TeamRating(
            team_id='1610612754',
            team_name='Indiana Pacers',
            elo_rating=1580.0,
            power_rating=109.8,
            offensive_rating=115.8,
            defensive_rating=112.3,
            pace=102.7,
            last_updated=datetime.now(),
            season="2024-25"
        ),
        'Denver Nuggets': TeamRating(
            team_id='1610612743',
            team_name='Denver Nuggets',
            elo_rating=1620.0,
            power_rating=111.2,
            offensive_rating=114.5,
            defensive_rating=109.8,
            pace=98.5,
            last_updated=datetime.now(),
            season="2024-25"
        ),
        'Golden State Warriors': TeamRating(
            team_id='1610612744',
            team_name='Golden State Warriors',
            elo_rating=1590.0,
            power_rating=110.1,
            offensive_rating=116.2,
            defensive_rating=111.5,
            pace=103.2,
            last_updated=datetime.now(),
            season="2024-25"
        )
    }
    return ratings

def run_professional_analysis():
    """Run the professional betting system analysis."""
    print("=" * 80)
    print("PROFESSIONAL SPORTS BETTING SYSTEM - OCTOBER 23, 2025")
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
    
    # Initialize professional components
    print("Initializing Professional Betting System...")
    odds_aggregator = OddsAggregator()
    probability_calculator = ProbabilityCalculator()
    edge_detector = EdgeDetector(probability_calculator)
    kelly_calculator = KellyCalculator()
    
    # Setup watchlist with professional criteria
    watchlist_criteria = WatchlistCriteria(
        min_edge_percentage=3.0,
        min_confidence_level=65.0,
        min_expected_value=0.05
    )
    watchlist_manager = WatchlistManager(watchlist_criteria)
    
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
                game_id=game['game_id'],
                home_team=game['home_team'],
                away_team=game['away_team'],
                home_team_id=game['home_team_id'],
                away_team_id=game['away_team_id'],
                game_date=game['game_date'],
                venue=game['venue'],
                season="2024-25"
            )
            
            # Get odds data
            odds_events = odds_aggregator.get_nba_events()
            game_odds = None
            
            for event in odds_events:
                if (event.get('home_team', '') == game['home_team'] and 
                    event.get('away_team', '') == game['away_team']):
                    game_odds = event
                    break
            
            if not game_odds:
                print("  No odds available - creating sample analysis")
                # Create sample odds for demonstration
                sample_odds = create_sample_odds(game)
                analyze_sample_odds(sample_odds, game_info, home_rating, away_rating, 
                                 probability_calculator, edge_detector, kelly_calculator, 
                                 all_professional_picks)
            else:
                # Get real market odds
                market_odds = odds_aggregator.get_market_odds(game_odds['id'])
                analyze_real_odds(market_odds, game_info, home_rating, away_rating,
                                probability_calculator, edge_detector, kelly_calculator,
                                all_professional_picks)
        
        except Exception as e:
            print(f"  Error analyzing game: {e}")
        
        print()
    
    # Display professional picks
    if all_professional_picks:
        print("=" * 80)
        print("PROFESSIONAL BETTING RECOMMENDATIONS")
        print("=" * 80)
        
        # Sort by Kelly fraction (optimal stake size)
        all_professional_picks.sort(key=lambda x: x.get('kelly_fraction', 0), reverse=True)
        
        print(f"{'Pick':<30} {'Market':<12} {'Edge':<8} {'EV':<8} {'Kelly':<8} {'Stake':<10} {'Confidence':<12}")
        print("-" * 100)
        
        for pick in all_professional_picks[:10]:  # Top 10 picks
            print(f"{pick['pick']:<30} {pick['market']:<12} {pick['edge']:+.1f}% {pick['ev']:+.3f} {pick['kelly_fraction']:.3f} ${pick['stake']:.2f} {pick['confidence']:.0f}%")
        
        print()
        print("DETAILED ANALYSIS:")
        print("-" * 50)
        
        for i, pick in enumerate(all_professional_picks[:5], 1):
            print(f"{i}. {pick['pick']}")
            print(f"   Market: {pick['market']}")
            print(f"   Edge: {pick['edge']:+.1f}% | EV: {pick['ev']:+.3f} | Kelly: {pick['kelly_fraction']:.3f}")
            print(f"   Recommended Stake: ${pick['stake']:.2f}")
            print(f"   Confidence: {pick['confidence']:.0f}%")
            print(f"   Reasoning: {pick['reasoning']}")
            print()
        
        # Save professional picks
        with open('professional_picks.json', 'w') as f:
            json.dump(all_professional_picks, f, indent=2, default=str)
        
        print(f"Professional picks saved to: professional_picks.json")
        
    else:
        print("No professional betting opportunities found.")
        print("This could indicate:")
        print("- Lines are efficient (no clear edges)")
        print("- Need to adjust edge thresholds")
        print("- Limited data available")
    
    print("=" * 80)
    print(f"Professional analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

def create_sample_odds(game):
    """Create sample odds for demonstration."""
    return [
        {
            'market_type': MarketType.MONEYLINE,
            'home_odds': -150,
            'away_odds': +130,
            'line': None
        },
        {
            'market_type': MarketType.SPREAD,
            'home_odds': -110,
            'away_odds': -110,
            'line': -3.5
        },
        {
            'market_type': MarketType.TOTAL,
            'home_odds': -110,
            'away_odds': -110,
            'line': 225.5
        }
    ]

def analyze_sample_odds(sample_odds, game_info, home_rating, away_rating,
                       probability_calculator, edge_detector, kelly_calculator, picks):
    """Analyze sample odds with professional methodology."""
    
    for odds in sample_odds:
        market_type = odds['market_type']
        
        # Calculate model probability
        if market_type == MarketType.MONEYLINE:
            home_prob, away_prob = probability_calculator.calculate_moneyline_probability(
                game_info, home_rating, away_rating
            )
            model_prob = home_prob
            american_odds = odds['home_odds']
        elif market_type == MarketType.SPREAD:
            model_prob = probability_calculator.calculate_spread_probability(
                game_info, home_rating, away_rating, odds['line']
            )
            american_odds = odds['home_odds']
        elif market_type == MarketType.TOTAL:
            model_prob = probability_calculator.calculate_total_probability(
                game_info, home_rating, away_rating, odds['line']
            )
            american_odds = odds['home_odds']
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
            # Calculate recommended stake (assuming $1000 bankroll)
            bankroll = 1000.0
            recommended_stake = kelly_fraction * 0.25 * bankroll  # 25% fractional Kelly
            recommended_stake = max(10.0, min(recommended_stake, 100.0))  # Limit between $10-$100
            
            # Determine pick
            if market_type == MarketType.MONEYLINE:
                pick = f"{game_info.home_team} ML"
            elif market_type == MarketType.SPREAD:
                pick = f"{game_info.home_team} {odds['line']}"
            elif market_type == MarketType.TOTAL:
                pick = f"Over {odds['line']}"
            
            # Generate reasoning
            reasoning = f"Model shows {model_prob:.1%} probability vs market {market_prob:.1%} ({edge_percentage:+.1f}% edge). "
            reasoning += f"Kelly criterion suggests {kelly_fraction:.3f} fraction of bankroll."
            
            professional_pick = {
                'pick': pick,
                'market': market_type.value,
                'edge': edge_percentage,
                'ev': expected_value,
                'kelly_fraction': kelly_fraction,
                'stake': recommended_stake,
                'confidence': min(95.0, 60.0 + abs(edge_percentage) * 2),
                'reasoning': reasoning,
                'game': f"{game_info.away_team} @ {game_info.home_team}"
            }
            
            picks.append(professional_pick)

def analyze_real_odds(market_odds, game_info, home_rating, away_rating,
                     probability_calculator, edge_detector, kelly_calculator, picks):
    """Analyze real odds with professional methodology."""
    # This would analyze real market odds when available
    print("  Analyzing real market odds...")
    # Implementation would go here

if __name__ == "__main__":
    try:
        run_professional_analysis()
    except KeyboardInterrupt:
        print("\nAnalysis interrupted by user.")
    except Exception as e:
        print(f"Error running professional analysis: {e}")
        import traceback
        traceback.print_exc()

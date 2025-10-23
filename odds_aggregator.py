"""
Professional Sports Betting System - Odds Aggregator
Multi-book odds aggregation with line shopping capabilities.
"""

import requests
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import json

from models import MarketOdds, MarketType, Bookmaker, GameInfo, american_to_decimal, decimal_to_implied_prob


@dataclass
class OddsProvider:
    """Configuration for an odds provider."""
    name: str
    api_key: str
    base_url: str
    rate_limit: float = 1.0  # Seconds between requests
    last_request: datetime = None
    active: bool = True


class OddsAggregator:
    """Multi-book odds aggregator with line shopping."""
    
    def __init__(self):
        self.providers = {}
        self.odds_cache = {}
        self.cache_duration = 300  # 5 minutes
        
        # Initialize providers
        self._setup_providers()
    
    def _setup_providers(self):
        """Setup odds providers."""
        # The Odds API (aggregates multiple books)
        self.providers['odds_api'] = OddsProvider(
            name='The Odds API',
            api_key='ef07aa01aee4bd21a6f36a933729d6dc',
            base_url='https://api.the-odds-api.com/v4',
            rate_limit=1.0
        )
        
        # Add more providers as needed
        # self.providers['pinnacle'] = OddsProvider(...)
        # self.providers['betmgm'] = OddsProvider(...)
    
    def _rate_limit_check(self, provider_name: str):
        """Check and enforce rate limits."""
        provider = self.providers.get(provider_name)
        if not provider or not provider.active:
            return False
        
        if provider.last_request:
            time_since_last = (datetime.now() - provider.last_request).total_seconds()
            if time_since_last < provider.rate_limit:
                time.sleep(provider.rate_limit - time_since_last)
        
        provider.last_request = datetime.now()
        return True
    
    def get_nba_events(self) -> List[Dict]:
        """Get NBA events from The Odds API."""
        if not self._rate_limit_check('odds_api'):
            return []
        
        try:
            provider = self.providers['odds_api']
            url = f"{provider.base_url}/sports/basketball_nba/events"
            params = {'apiKey': provider.api_key}
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Odds API error: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Error fetching NBA events: {e}")
            return []
    
    def get_market_odds(self, event_id: str, markets: List[str] = None) -> List[MarketOdds]:
        """Get odds for specific markets from The Odds API."""
        if not self._rate_limit_check('odds_api'):
            return []
        
        if markets is None:
            markets = [
                'h2h',  # Moneyline
                'spreads',  # Point spreads
                'totals',  # Over/Under
                'player_points',
                'player_rebounds', 
                'player_assists'
            ]
        
        try:
            provider = self.providers['odds_api']
            url = f"{provider.base_url}/sports/basketball_nba/events/{event_id}/odds"
            params = {
                'apiKey': provider.api_key,
                'regions': 'us',
                'markets': ','.join(markets),
                'oddsFormat': 'american'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                return self._parse_odds_response(response.json(), event_id)
            else:
                print(f"Market odds API error: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Error fetching market odds: {e}")
            return []
    
    def _parse_odds_response(self, data: Dict, event_id: str) -> List[MarketOdds]:
        """Parse odds API response into MarketOdds objects."""
        odds_list = []
        
        if 'bookmakers' not in data:
            return odds_list
        
        for bookmaker_data in data['bookmakers']:
            bookmaker_name = bookmaker_data['title'].lower()
            
            # Map bookmaker names to our enum
            bookmaker_enum = self._map_bookmaker(bookmaker_name)
            if not bookmaker_enum:
                continue
            
            for market_data in bookmaker_data.get('markets', []):
                market_type = self._map_market_type(market_data['key'])
                if not market_type:
                    continue
                
                for outcome in market_data.get('outcomes', []):
                    american_odds = outcome.get('price', 0)
                    if american_odds == 0:
                        continue
                    
                    decimal_odds = american_to_decimal(american_odds)
                    implied_prob = decimal_to_implied_prob(decimal_odds)
                    
                    market_odds = MarketOdds(
                        market_id=f"{event_id}_{market_type.value}_{outcome.get('description', '')}",
                        game_id=event_id,
                        market_type=market_type,
                        bookmaker=bookmaker_enum,
                        american_odds=american_odds,
                        decimal_odds=decimal_odds,
                        implied_probability=implied_prob,
                        line=outcome.get('point'),
                        player_id=outcome.get('player_id'),
                        last_updated=datetime.now()
                    )
                    
                    odds_list.append(market_odds)
        
        return odds_list
    
    def _map_bookmaker(self, bookmaker_name: str) -> Optional[Bookmaker]:
        """Map bookmaker name to enum."""
        name_mapping = {
            'fanduel': Bookmaker.FANDUEL,
            'draftkings': Bookmaker.DRAFTKINGS,
            'betmgm': Bookmaker.BETMGM,
            'caesars': Bookmaker.CAESARS,
            'pinnacle': Bookmaker.PINNACLE,
            'odds_api': Bookmaker.ODDS_API
        }
        
        for key, value in name_mapping.items():
            if key in bookmaker_name:
                return value
        
        return None
    
    def _map_market_type(self, market_key: str) -> Optional[MarketType]:
        """Map market key to MarketType enum."""
        mapping = {
            'h2h': MarketType.MONEYLINE,
            'spreads': MarketType.SPREAD,
            'totals': MarketType.TOTAL,
            'player_points': MarketType.PLAYER_POINTS,
            'player_rebounds': MarketType.PLAYER_REBOUNDS,
            'player_assists': MarketType.PLAYER_ASSISTS
        }
        
        return mapping.get(market_key)
    
    def line_shop(self, market_id: str, market_type: MarketType) -> Dict[str, MarketOdds]:
        """Find best odds across all books for a specific market."""
        best_odds = {}
        
        # Get all odds for this market
        all_odds = self.odds_cache.get(market_id, [])
        
        if not all_odds:
            return best_odds
        
        # Group by bookmaker and find best odds for each outcome
        bookmaker_odds = {}
        for odds in all_odds:
            if odds.market_type != market_type:
                continue
            
            bookmaker = odds.bookmaker.value
            if bookmaker not in bookmaker_odds:
                bookmaker_odds[bookmaker] = []
            bookmaker_odds[bookmaker].append(odds)
        
        # Find best odds for each bookmaker
        for bookmaker, odds_list in bookmaker_odds.items():
            if odds_list:
                # Sort by decimal odds (highest first for positive EV)
                best_odds[bookmaker] = max(odds_list, key=lambda x: x.decimal_odds)
        
        return best_odds
    
    def get_best_odds(self, market_id: str, market_type: MarketType) -> Optional[MarketOdds]:
        """Get the single best odds for a market."""
        best_odds = self.line_shop(market_id, market_type)
        
        if not best_odds:
            return None
        
        # Return the odds with highest decimal odds (best payout)
        return max(best_odds.values(), key=lambda x: x.decimal_odds)
    
    def update_odds_cache(self, event_id: str):
        """Update odds cache for an event."""
        cache_key = f"event_{event_id}"
        
        # Check if cache is still valid
        if cache_key in self.odds_cache:
            cache_time = self.odds_cache[cache_key].get('timestamp', 0)
            if time.time() - cache_time < self.cache_duration:
                return
        
        # Fetch fresh odds
        markets = ['h2h', 'spreads', 'totals', 'player_points', 'player_rebounds', 'player_assists']
        odds_list = self.get_market_odds(event_id, markets)
        
        # Group by market_id
        market_odds = {}
        for odds in odds_list:
            if odds.market_id not in market_odds:
                market_odds[odds.market_id] = []
            market_odds[odds.market_id].append(odds)
        
        # Update cache
        self.odds_cache[cache_key] = {
            'odds': market_odds,
            'timestamp': time.time()
        }
    
    def get_cached_odds(self, event_id: str) -> Dict[str, List[MarketOdds]]:
        """Get cached odds for an event."""
        cache_key = f"event_{event_id}"
        
        if cache_key in self.odds_cache:
            cache_data = self.odds_cache[cache_key]
            # Check if cache is still valid
            if time.time() - cache_data['timestamp'] < self.cache_duration:
                return cache_data['odds']
        
        # Cache is stale or doesn't exist, update it
        self.update_odds_cache(event_id)
        
        if cache_key in self.odds_cache:
            return self.odds_cache[cache_key]['odds']
        
        return {}
    
    def find_arbitrage_opportunities(self, event_id: str) -> List[Dict]:
        """Find arbitrage opportunities across books."""
        arbitrage_opportunities = []
        
        cached_odds = self.get_cached_odds(event_id)
        
        for market_id, odds_list in cached_odds.items():
            if len(odds_list) < 2:
                continue
            
            # Group by market type and outcome
            market_groups = {}
            for odds in odds_list:
                key = f"{odds.market_type.value}_{odds.line}_{odds.player_id}"
                if key not in market_groups:
                    market_groups[key] = []
                market_groups[key].append(odds)
            
            # Check for arbitrage in each group
            for group_key, group_odds in market_groups.items():
                if len(group_odds) < 2:
                    continue
                
                # Calculate total implied probability
                total_implied_prob = sum(odds.implied_probability for odds in group_odds)
                
                # If total implied probability < 1.0, there's an arbitrage opportunity
                if total_implied_prob < 0.95:  # 5% margin for safety
                    arbitrage_opportunities.append({
                        'market_id': market_id,
                        'group_key': group_key,
                        'odds': group_odds,
                        'total_implied_prob': total_implied_prob,
                        'arbitrage_percentage': (1.0 - total_implied_prob) * 100
                    })
        
        return arbitrage_opportunities
    
    def get_line_movement(self, market_id: str, hours_back: int = 24) -> List[Dict]:
        """Track line movement over time (requires historical data storage)."""
        # This would require storing historical odds data
        # For now, return empty list
        return []
    
    def compare_books(self, event_id: str) -> Dict[str, Dict]:
        """Compare odds across all books for an event."""
        comparison = {}
        
        cached_odds = self.get_cached_odds(event_id)
        
        for market_id, odds_list in cached_odds.items():
            if not odds_list:
                continue
            
            market_type = odds_list[0].market_type.value
            comparison[market_id] = {
                'market_type': market_type,
                'books': {}
            }
            
            for odds in odds_list:
                bookmaker = odds.bookmaker.value
                comparison[market_id]['books'][bookmaker] = {
                    'american_odds': odds.american_odds,
                    'decimal_odds': odds.decimal_odds,
                    'implied_probability': odds.implied_probability,
                    'line': odds.line,
                    'last_updated': odds.last_updated.isoformat()
                }
        
        return comparison
    
    def get_market_summary(self, event_id: str) -> Dict:
        """Get summary of all markets for an event."""
        summary = {
            'event_id': event_id,
            'markets': {},
            'best_odds': {},
            'arbitrage_opportunities': 0,
            'last_updated': datetime.now().isoformat()
        }
        
        cached_odds = self.get_cached_odds(event_id)
        
        for market_id, odds_list in cached_odds.items():
            if not odds_list:
                continue
            
            market_type = odds_list[0].market_type.value
            summary['markets'][market_type] = {
                'total_books': len(set(odds.bookmaker for odds in odds_list)),
                'best_decimal_odds': max(odds.decimal_odds for odds in odds_list),
                'worst_decimal_odds': min(odds.decimal_odds for odds in odds_list),
                'odds_range': max(odds.decimal_odds for odds in odds_list) - min(odds.decimal_odds for odds in odds_list)
            }
            
            # Find best odds for this market
            best_odds = self.get_best_odds(market_id, odds_list[0].market_type)
            if best_odds:
                summary['best_odds'][market_type] = {
                    'bookmaker': best_odds.bookmaker.value,
                    'decimal_odds': best_odds.decimal_odds,
                    'american_odds': best_odds.american_odds
                }
        
        # Count arbitrage opportunities
        arbitrage_ops = self.find_arbitrage_opportunities(event_id)
        summary['arbitrage_opportunities'] = len(arbitrage_ops)
        
        return summary


class LineMovementTracker:
    """Track line movement and sharp money indicators."""
    
    def __init__(self):
        self.movement_history = {}
        self.sharp_indicators = {}
    
    def track_movement(self, market_id: str, odds: MarketOdds):
        """Track line movement for a market."""
        if market_id not in self.movement_history:
            self.movement_history[market_id] = []
        
        self.movement_history[market_id].append({
            'timestamp': datetime.now(),
            'bookmaker': odds.bookmaker.value,
            'decimal_odds': odds.decimal_odds,
            'american_odds': odds.american_odds,
            'line': odds.line
        })
        
        # Keep only last 24 hours of data
        cutoff_time = datetime.now() - timedelta(hours=24)
        self.movement_history[market_id] = [
            entry for entry in self.movement_history[market_id]
            if entry['timestamp'] > cutoff_time
        ]
    
    def detect_sharp_movement(self, market_id: str) -> Dict:
        """Detect sharp money movement indicators."""
        if market_id not in self.movement_history:
            return {'sharp_movement': False}
        
        history = self.movement_history[market_id]
        if len(history) < 2:
            return {'sharp_movement': False}
        
        # Analyze movement patterns
        recent_movement = history[-5:] if len(history) >= 5 else history
        
        # Check for rapid line movement
        odds_changes = []
        for i in range(1, len(recent_movement)):
            change = abs(recent_movement[i]['decimal_odds'] - recent_movement[i-1]['decimal_odds'])
            odds_changes.append(change)
        
        avg_change = sum(odds_changes) / len(odds_changes) if odds_changes else 0
        
        # Sharp movement if average change > 0.1 (10% in decimal odds)
        sharp_movement = avg_change > 0.1
        
        return {
            'sharp_movement': sharp_movement,
            'average_change': avg_change,
            'total_movements': len(history),
            'recent_trend': 'up' if recent_movement[-1]['decimal_odds'] > recent_movement[0]['decimal_odds'] else 'down'
        }
    
    def get_movement_summary(self, market_id: str) -> Dict:
        """Get movement summary for a market."""
        if market_id not in self.movement_history:
            return {'no_data': True}
        
        history = self.movement_history[market_id]
        if not history:
            return {'no_data': True}
        
        first_entry = history[0]
        last_entry = history[-1]
        
        return {
            'market_id': market_id,
            'first_odds': first_entry['decimal_odds'],
            'last_odds': last_entry['decimal_odds'],
            'total_change': last_entry['decimal_odds'] - first_entry['decimal_odds'],
            'percent_change': ((last_entry['decimal_odds'] - first_entry['decimal_odds']) / first_entry['decimal_odds']) * 100,
            'movements_count': len(history),
            'time_span_hours': (last_entry['timestamp'] - first_entry['timestamp']).total_seconds() / 3600,
            'sharp_movement': self.detect_sharp_movement(market_id)['sharp_movement']
        }


# Example usage and testing
if __name__ == "__main__":
    aggregator = OddsAggregator()
    
    # Get NBA events
    print("Fetching NBA events...")
    events = aggregator.get_nba_events()
    
    if events:
        print(f"Found {len(events)} NBA events")
        
        # Get odds for first event
        event_id = events[0]['id']
        print(f"Getting odds for event: {event_id}")
        
        odds_list = aggregator.get_market_odds(event_id)
        print(f"Found {len(odds_list)} odds entries")
        
        # Show market summary
        summary = aggregator.get_market_summary(event_id)
        print(f"Market summary: {json.dumps(summary, indent=2)}")
        
        # Check for arbitrage
        arbitrage_ops = aggregator.find_arbitrage_opportunities(event_id)
        print(f"Found {len(arbitrage_ops)} arbitrage opportunities")
        
    else:
        print("No NBA events found")

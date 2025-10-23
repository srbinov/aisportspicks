"""
Professional Sports Betting System - Watchlist System
High-priority matchup flagging with edge thresholds and automated monitoring.
"""

import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, field
import json

from models import (
    ModelProjection, MarketOdds, GameInfo, TeamRating, PlayerUsage,
    MarketType, BetType, ParlayCandidate
)


@dataclass
class WatchlistCriteria:
    """Criteria for adding items to watchlist."""
    min_edge_percentage: float = 3.0  # Minimum edge to flag
    min_confidence_level: float = 60.0  # Minimum confidence level
    min_expected_value: float = 0.05  # Minimum expected value
    max_line_volatility: float = 0.1  # Maximum line volatility
    min_games_remaining: int = 2  # Minimum hours until game start
    max_games_remaining: int = 24  # Maximum hours until game start
    preferred_markets: List[MarketType] = field(default_factory=lambda: [
        MarketType.MONEYLINE, MarketType.SPREAD, MarketType.TOTAL,
        MarketType.PLAYER_POINTS, MarketType.PLAYER_REBOUNDS, MarketType.PLAYER_ASSISTS
    ])
    excluded_teams: Set[str] = field(default_factory=set)
    excluded_players: Set[str] = field(default_factory=set)


@dataclass
class WatchlistItem:
    """Item on the betting watchlist."""
    item_id: str
    item_type: str  # "single_market", "parlay", "game"
    market_id: Optional[str] = None
    parlay_id: Optional[str] = None
    game_id: Optional[str] = None
    projection: Optional[ModelProjection] = None
    parlay_candidate: Optional[ParlayCandidate] = None
    game_info: Optional[GameInfo] = None
    priority_score: float = 0.0
    edge_percentage: float = 0.0
    expected_value: float = 0.0
    confidence_level: float = 0.0
    time_to_game: timedelta = field(default_factory=lambda: timedelta(hours=24))
    added_at: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)
    status: str = "active"  # "active", "expired", "bet_placed", "removed"
    notes: str = ""
    alerts_sent: List[str] = field(default_factory=list)


@dataclass
class WatchlistAlert:
    """Alert for watchlist items."""
    alert_id: str
    item_id: str
    alert_type: str  # "new_opportunity", "edge_increased", "edge_decreased", "line_moved", "expiring_soon"
    message: str
    priority: str  # "low", "medium", "high", "critical"
    timestamp: datetime = field(default_factory=datetime.now)
    acknowledged: bool = False


class WatchlistManager:
    """Manage the betting watchlist and priority flagging."""
    
    def __init__(self, criteria: WatchlistCriteria = None):
        self.criteria = criteria or WatchlistCriteria()
        self.watchlist_items: Dict[str, WatchlistItem] = {}
        self.alerts: List[WatchlistAlert] = []
        self.alert_subscribers = []
        self.update_interval = 300  # 5 minutes
        self.last_update = datetime.min
        
        # Priority scoring weights
        self.priority_weights = {
            "edge_percentage": 0.3,
            "expected_value": 0.25,
            "confidence_level": 0.2,
            "time_urgency": 0.15,
            "market_type": 0.1
        }
    
    def add_single_market(self, projection: ModelProjection, 
                         market_odds: MarketOdds,
                         game_info: GameInfo) -> Optional[WatchlistItem]:
        """Add a single market to the watchlist."""
        
        # Check if meets criteria
        if not self._meets_criteria(projection, market_odds, game_info):
            return None
        
        # Calculate priority score
        priority_score = self._calculate_priority_score(projection, game_info)
        
        # Create watchlist item
        item_id = f"market_{projection.market_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        item = WatchlistItem(
            item_id=item_id,
            item_type="single_market",
            market_id=projection.market_id,
            game_id=game_info.game_id,
            projection=projection,
            game_info=game_info,
            priority_score=priority_score,
            edge_percentage=projection.edge_percentage,
            expected_value=projection.expected_value,
            confidence_level=projection.confidence_level,
            time_to_game=self._calculate_time_to_game(game_info.game_date),
            notes=f"Edge: {projection.edge_percentage:+.1f}%, EV: {projection.expected_value:+.3f}"
        )
        
        self.watchlist_items[item_id] = item
        
        # Send alert for new opportunity
        self._send_alert("new_opportunity", item, "medium")
        
        return item
    
    def add_parlay(self, parlay_candidate: ParlayCandidate,
                   game_info: GameInfo) -> Optional[WatchlistItem]:
        """Add a parlay to the watchlist."""
        
        # Check if meets criteria
        if not self._meets_parlay_criteria(parlay_candidate, game_info):
            return None
        
        # Calculate priority score
        priority_score = self._calculate_parlay_priority_score(parlay_candidate, game_info)
        
        # Create watchlist item
        item_id = f"parlay_{parlay_candidate.parlay_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        item = WatchlistItem(
            item_id=item_id,
            item_type="parlay",
            parlay_id=parlay_candidate.parlay_id,
            game_id=game_info.game_id,
            parlay_candidate=parlay_candidate,
            game_info=game_info,
            priority_score=priority_score,
            edge_percentage=0.0,  # Parlays don't have single edge percentage
            expected_value=parlay_candidate.expected_value,
            confidence_level=parlay_candidate.confidence_score * 100,
            time_to_game=self._calculate_time_to_game(game_info.game_date),
            notes=f"Parlay EV: {parlay_candidate.expected_value:+.3f}, Confidence: {parlay_candidate.confidence_score:.1%}"
        )
        
        self.watchlist_items[item_id] = item
        
        # Send alert for new parlay opportunity
        self._send_alert("new_opportunity", item, "medium")
        
        return item
    
    def _meets_criteria(self, projection: ModelProjection, 
                       market_odds: MarketOdds,
                       game_info: GameInfo) -> bool:
        """Check if projection meets watchlist criteria."""
        
        # Check edge percentage
        if abs(projection.edge_percentage) < self.criteria.min_edge_percentage:
            return False
        
        # Check confidence level
        if projection.confidence_level < self.criteria.min_confidence_level:
            return False
        
        # Check expected value
        if projection.expected_value < self.criteria.min_expected_value:
            return False
        
        # Check market type
        if projection.market_type not in self.criteria.preferred_markets:
            return False
        
        # Check time to game
        time_to_game = self._calculate_time_to_game(game_info.game_date)
        if time_to_game < timedelta(hours=self.criteria.min_games_remaining):
            return False
        if time_to_game > timedelta(hours=self.criteria.max_games_remaining):
            return False
        
        # Check excluded teams/players
        if game_info.home_team in self.criteria.excluded_teams:
            return False
        if game_info.away_team in self.criteria.excluded_teams:
            return False
        
        return True
    
    def _meets_parlay_criteria(self, parlay_candidate: ParlayCandidate,
                              game_info: GameInfo) -> bool:
        """Check if parlay meets watchlist criteria."""
        
        # Check expected value
        if parlay_candidate.expected_value < self.criteria.min_expected_value:
            return False
        
        # Check confidence score
        if parlay_candidate.confidence_score < (self.criteria.min_confidence_level / 100):
            return False
        
        # Check correlation risk
        if parlay_candidate.correlation_risk > 0.5:
            return False
        
        # Check time to game
        time_to_game = self._calculate_time_to_game(game_info.game_date)
        if time_to_game < timedelta(hours=self.criteria.min_games_remaining):
            return False
        if time_to_game > timedelta(hours=self.criteria.max_games_remaining):
            return False
        
        return True
    
    def _calculate_priority_score(self, projection: ModelProjection,
                                 game_info: GameInfo) -> float:
        """Calculate priority score for a single market."""
        
        # Edge percentage score (0-100)
        edge_score = min(100, abs(projection.edge_percentage) * 10)
        
        # Expected value score (0-100)
        ev_score = min(100, projection.expected_value * 1000)
        
        # Confidence score (0-100)
        confidence_score = projection.confidence_level
        
        # Time urgency score (0-100, higher for closer games)
        time_to_game = self._calculate_time_to_game(game_info.game_date)
        time_urgency = max(0, 100 - (time_to_game.total_seconds() / 3600) * 4)
        
        # Market type score (0-100)
        market_type_scores = {
            MarketType.MONEYLINE: 100,
            MarketType.SPREAD: 90,
            MarketType.TOTAL: 80,
            MarketType.PLAYER_POINTS: 70,
            MarketType.PLAYER_REBOUNDS: 60,
            MarketType.PLAYER_ASSISTS: 60
        }
        market_score = market_type_scores.get(projection.market_type, 50)
        
        # Calculate weighted score
        priority_score = (
            edge_score * self.priority_weights["edge_percentage"] +
            ev_score * self.priority_weights["expected_value"] +
            confidence_score * self.priority_weights["confidence_level"] +
            time_urgency * self.priority_weights["time_urgency"] +
            market_score * self.priority_weights["market_type"]
        )
        
        return priority_score
    
    def _calculate_parlay_priority_score(self, parlay_candidate: ParlayCandidate,
                                       game_info: GameInfo) -> float:
        """Calculate priority score for a parlay."""
        
        # Expected value score (0-100)
        ev_score = min(100, parlay_candidate.expected_value * 1000)
        
        # Confidence score (0-100)
        confidence_score = parlay_candidate.confidence_score * 100
        
        # Time urgency score
        time_to_game = self._calculate_time_to_game(game_info.game_date)
        time_urgency = max(0, 100 - (time_to_game.total_seconds() / 3600) * 4)
        
        # Correlation risk penalty
        correlation_penalty = parlay_candidate.correlation_risk * 50
        
        # Calculate weighted score
        priority_score = (
            ev_score * 0.4 +
            confidence_score * 0.3 +
            time_urgency * 0.2 +
            (100 - correlation_penalty) * 0.1
        )
        
        return priority_score
    
    def _calculate_time_to_game(self, game_date: datetime) -> timedelta:
        """Calculate time remaining until game start."""
        return game_date - datetime.now()
    
    def update_watchlist(self, new_projections: List[ModelProjection],
                        new_parlays: List[ParlayCandidate],
                        market_odds: List[MarketOdds],
                        game_info: Dict[str, GameInfo]):
        """Update watchlist with new projections and parlays."""
        
        current_time = datetime.now()
        
        # Check if update is needed
        if (current_time - self.last_update).seconds < self.update_interval:
            return
        
        # Update existing items
        self._update_existing_items(new_projections, new_parlays, market_odds)
        
        # Add new items
        self._add_new_items(new_projections, new_parlays, market_odds, game_info)
        
        # Remove expired items
        self._remove_expired_items()
        
        self.last_update = current_time
        
        print(f"Updated watchlist: {len(self.watchlist_items)} active items")
    
    def _update_existing_items(self, new_projections: List[ModelProjection],
                              new_parlays: List[ParlayCandidate],
                              market_odds: List[MarketOdds]):
        """Update existing watchlist items with new data."""
        
        # Create lookup dictionaries
        projection_lookup = {p.market_id: p for p in new_projections}
        parlay_lookup = {p.parlay_id: p for p in new_parlays}
        odds_lookup = {o.market_id: o for o in market_odds}
        
        for item_id, item in self.watchlist_items.items():
            if item.status != "active":
                continue
            
            updated = False
            
            # Update single market items
            if item.item_type == "single_market" and item.market_id:
                if item.market_id in projection_lookup:
                    new_projection = projection_lookup[item.market_id]
                    
                    # Check for significant changes
                    edge_change = abs(new_projection.edge_percentage - item.edge_percentage)
                    ev_change = abs(new_projection.expected_value - item.expected_value)
                    
                    if edge_change > 1.0 or ev_change > 0.02:
                        # Update item
                        item.projection = new_projection
                        item.edge_percentage = new_projection.edge_percentage
                        item.expected_value = new_projection.expected_value
                        item.confidence_level = new_projection.confidence_level
                        item.priority_score = self._calculate_priority_score(new_projection, item.game_info)
                        item.last_updated = datetime.now()
                        updated = True
                        
                        # Send alert for significant change
                        if edge_change > 2.0:
                            self._send_alert("edge_increased" if new_projection.edge_percentage > item.edge_percentage else "edge_decreased", item, "high")
            
            # Update parlay items
            elif item.item_type == "parlay" and item.parlay_id:
                if item.parlay_id in parlay_lookup:
                    new_parlay = parlay_lookup[item.parlay_id]
                    
                    # Check for significant changes
                    ev_change = abs(new_parlay.expected_value - item.expected_value)
                    
                    if ev_change > 0.02:
                        # Update item
                        item.parlay_candidate = new_parlay
                        item.expected_value = new_parlay.expected_value
                        item.confidence_level = new_parlay.confidence_score * 100
                        item.priority_score = self._calculate_parlay_priority_score(new_parlay, item.game_info)
                        item.last_updated = datetime.now()
                        updated = True
            
            if updated:
                print(f"Updated watchlist item: {item_id}")
    
    def _add_new_items(self, new_projections: List[ModelProjection],
                      new_parlays: List[ParlayCandidate],
                      market_odds: List[MarketOdds],
                      game_info: Dict[str, GameInfo]):
        """Add new items to watchlist."""
        
        # Add new single markets
        for projection in new_projections:
            if projection.market_id in [item.market_id for item in self.watchlist_items.values() if item.item_type == "single_market"]:
                continue  # Already in watchlist
            
            # Find corresponding odds and game info
            market_odds_item = next((o for o in market_odds if o.market_id == projection.market_id), None)
            game_info_item = game_info.get(projection.game_id)
            
            if market_odds_item and game_info_item:
                self.add_single_market(projection, market_odds_item, game_info_item)
        
        # Add new parlays
        for parlay in new_parlays:
            if parlay.parlay_id in [item.parlay_id for item in self.watchlist_items.values() if item.item_type == "parlay"]:
                continue  # Already in watchlist
            
            # Find corresponding game info
            game_info_item = game_info.get(parlay.legs[0].market_id.split('_')[0])  # Extract game_id from market_id
            
            if game_info_item:
                self.add_parlay(parlay, game_info_item)
    
    def _remove_expired_items(self):
        """Remove expired items from watchlist."""
        
        current_time = datetime.now()
        expired_items = []
        
        for item_id, item in self.watchlist_items.items():
            if item.status != "active":
                continue
            
            # Check if game has started
            if item.game_info and item.game_info.game_date < current_time:
                item.status = "expired"
                expired_items.append(item_id)
                continue
            
            # Check if too close to game start
            time_to_game = self._calculate_time_to_game(item.game_info.game_date)
            if time_to_game < timedelta(minutes=30):
                item.status = "expired"
                expired_items.append(item_id)
                self._send_alert("expiring_soon", item, "critical")
                continue
        
        for item_id in expired_items:
            del self.watchlist_items[item_id]
        
        if expired_items:
            print(f"Removed {len(expired_items)} expired items from watchlist")
    
    def _send_alert(self, alert_type: str, item: WatchlistItem, priority: str):
        """Send alert for watchlist item."""
        
        alert = WatchlistAlert(
            alert_id=f"{alert_type}_{item.item_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            item_id=item.item_id,
            alert_type=alert_type,
            message=self._generate_alert_message(alert_type, item),
            priority=priority
        )
        
        self.alerts.append(alert)
        item.alerts_sent.append(alert.alert_id)
        
        # Notify subscribers
        for subscriber in self.alert_subscribers:
            try:
                subscriber(alert)
            except Exception as e:
                print(f"Error sending alert to subscriber: {e}")
    
    def _generate_alert_message(self, alert_type: str, item: WatchlistItem) -> str:
        """Generate alert message."""
        
        if alert_type == "new_opportunity":
            return f"New betting opportunity: {item.item_type} with {item.edge_percentage:+.1f}% edge, EV: {item.expected_value:+.3f}"
        elif alert_type == "edge_increased":
            return f"Edge increased for {item.item_type}: {item.edge_percentage:+.1f}%"
        elif alert_type == "edge_decreased":
            return f"Edge decreased for {item.item_type}: {item.edge_percentage:+.1f}%"
        elif alert_type == "expiring_soon":
            return f"Betting opportunity expiring soon: {item.item_type}"
        else:
            return f"Alert for {item.item_type}: {alert_type}"
    
    def get_high_priority_items(self, limit: int = 10) -> List[WatchlistItem]:
        """Get high priority watchlist items."""
        
        active_items = [item for item in self.watchlist_items.values() if item.status == "active"]
        active_items.sort(key=lambda x: x.priority_score, reverse=True)
        
        return active_items[:limit]
    
    def get_items_by_game(self, game_id: str) -> List[WatchlistItem]:
        """Get all watchlist items for a specific game."""
        
        return [
            item for item in self.watchlist_items.values()
            if item.game_id == game_id and item.status == "active"
        ]
    
    def get_items_by_market_type(self, market_type: MarketType) -> List[WatchlistItem]:
        """Get watchlist items by market type."""
        
        items = []
        for item in self.watchlist_items.values():
            if item.status != "active":
                continue
            
            if item.item_type == "single_market" and item.projection:
                if item.projection.market_type == market_type:
                    items.append(item)
            elif item.item_type == "parlay" and item.parlay_candidate:
                # Check if parlay contains this market type
                for leg in item.parlay_candidate.legs:
                    if leg.market_type == market_type:
                        items.append(item)
                        break
        
        return items
    
    def mark_item_as_bet_placed(self, item_id: str):
        """Mark watchlist item as bet placed."""
        
        if item_id in self.watchlist_items:
            self.watchlist_items[item_id].status = "bet_placed"
            print(f"Marked item {item_id} as bet placed")
    
    def remove_item(self, item_id: str, reason: str = ""):
        """Remove item from watchlist."""
        
        if item_id in self.watchlist_items:
            self.watchlist_items[item_id].status = "removed"
            if reason:
                self.watchlist_items[item_id].notes += f" | Removed: {reason}"
            print(f"Removed item {item_id} from watchlist")
    
    def add_alert_subscriber(self, callback_function):
        """Add subscriber for watchlist alerts."""
        self.alert_subscribers.append(callback_function)
    
    def get_watchlist_summary(self) -> Dict:
        """Get summary of watchlist status."""
        
        active_items = [item for item in self.watchlist_items.values() if item.status == "active"]
        
        summary = {
            "total_items": len(active_items),
            "by_type": {
                "single_markets": len([item for item in active_items if item.item_type == "single_market"]),
                "parlays": len([item for item in active_items if item.item_type == "parlay"])
            },
            "by_priority": {
                "high": len([item for item in active_items if item.priority_score >= 80]),
                "medium": len([item for item in active_items if 60 <= item.priority_score < 80]),
                "low": len([item for item in active_items if item.priority_score < 60])
            },
            "by_market_type": {},
            "total_expected_value": sum(item.expected_value for item in active_items),
            "average_priority_score": sum(item.priority_score for item in active_items) / len(active_items) if active_items else 0
        }
        
        # Count by market type
        for market_type in MarketType:
            count = len(self.get_items_by_market_type(market_type))
            if count > 0:
                summary["by_market_type"][market_type.value] = count
        
        return summary
    
    def export_watchlist(self, format_type: str = "json") -> str:
        """Export watchlist data."""
        
        if format_type == "json":
            data = {
                "criteria": {
                    "min_edge_percentage": self.criteria.min_edge_percentage,
                    "min_confidence_level": self.criteria.min_confidence_level,
                    "min_expected_value": self.criteria.min_expected_value,
                    "preferred_markets": [mt.value for mt in self.criteria.preferred_markets]
                },
                "items": []
            }
            
            for item in self.watchlist_items.values():
                item_data = {
                    "item_id": item.item_id,
                    "item_type": item.item_type,
                    "market_id": item.market_id,
                    "parlay_id": item.parlay_id,
                    "game_id": item.game_id,
                    "priority_score": item.priority_score,
                    "edge_percentage": item.edge_percentage,
                    "expected_value": item.expected_value,
                    "confidence_level": item.confidence_level,
                    "time_to_game": str(item.time_to_game),
                    "added_at": item.added_at.isoformat(),
                    "status": item.status,
                    "notes": item.notes
                }
                data["items"].append(item_data)
            
            return json.dumps(data, indent=2)
        
        return ""


# Example usage
if __name__ == "__main__":
    # Create watchlist manager
    criteria = WatchlistCriteria(
        min_edge_percentage=3.0,
        min_confidence_level=65.0,
        min_expected_value=0.05
    )
    
    watchlist_manager = WatchlistManager(criteria)
    
    # Set up alert subscriber
    def handle_watchlist_alert(alert):
        print(f"WATCHLIST ALERT [{alert.priority.upper()}]: {alert.message}")
    
    watchlist_manager.add_alert_subscriber(handle_watchlist_alert)
    
    # Example projections (would come from probability models)
    from models import ModelProjection, MarketType, GameInfo, MarketOdds, Bookmaker
    
    example_projection = ModelProjection(
        market_id="game1_moneyline",
        game_id="game1",
        market_type=MarketType.MONEYLINE,
        model_probability=0.55,
        confidence_level=75,
        edge_percentage=5.2,
        expected_value=0.08,
        kelly_fraction=0.12,
        reasoning="Home team advantage"
    )
    
    example_game = GameInfo(
        game_id="game1",
        home_team="Golden State Warriors",
        away_team="Los Angeles Lakers",
        home_team_id="1610612744",
        away_team_id="1610612747",
        game_date=datetime.now() + timedelta(hours=4),
        venue="Chase Center",
        season="2024-25"
    )
    
    example_odds = MarketOdds(
        market_id="game1_moneyline",
        game_id="game1",
        market_type=MarketType.MONEYLINE,
        bookmaker=Bookmaker.FANDUEL,
        american_odds=-110,
        decimal_odds=1.909,
        implied_probability=0.524
    )
    
    # Add to watchlist
    watchlist_item = watchlist_manager.add_single_market(example_projection, example_odds, example_game)
    
    if watchlist_item:
        print(f"Added to watchlist: {watchlist_item.item_id}")
        print(f"Priority score: {watchlist_item.priority_score:.1f}")
        print(f"Edge: {watchlist_item.edge_percentage:+.1f}%")
        print(f"Expected value: {watchlist_item.expected_value:+.3f}")
    
    # Get high priority items
    high_priority = watchlist_manager.get_high_priority_items(5)
    print(f"\nHigh priority items: {len(high_priority)}")
    
    for item in high_priority:
        print(f"  {item.item_id}: Priority {item.priority_score:.1f}, Edge {item.edge_percentage:+.1f}%")
    
    # Get watchlist summary
    summary = watchlist_manager.get_watchlist_summary()
    print(f"\nWatchlist Summary:")
    print(f"  Total items: {summary['total_items']}")
    print(f"  Single markets: {summary['by_type']['single_markets']}")
    print(f"  Parlays: {summary['by_type']['parlays']}")
    print(f"  High priority: {summary['by_priority']['high']}")
    print(f"  Total EV: {summary['total_expected_value']:+.3f}")
    
    # Export watchlist
    export_data = watchlist_manager.export_watchlist("json")
    print(f"\nExported watchlist data ({len(export_data)} characters)")

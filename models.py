"""
Professional Sports Betting System - Data Models
Implements the core data structures for team ratings, player usage, injury tracking, and market odds.
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum
import json


class MarketType(Enum):
    """Types of betting markets."""
    SPREAD = "spread"
    TOTAL = "total"
    MONEYLINE = "moneyline"
    PLAYER_POINTS = "player_points"
    PLAYER_REBOUNDS = "player_rebounds"
    PLAYER_ASSISTS = "player_assists"
    PLAYER_PRA = "player_pra"
    PLAYER_THREES = "player_threes"
    PLAYER_BLOCKS = "player_blocks"
    PLAYER_STEALS = "player_steals"


class BetType(Enum):
    """Types of bets."""
    SINGLE = "single"
    PARLAY = "parlay"
    TEASER = "teaser"


class Bookmaker(Enum):
    """Supported sportsbooks."""
    FANDUEL = "fanduel"
    DRAFTKINGS = "draftkings"
    BETMGM = "betmgm"
    CAESARS = "caesars"
    PINNACLE = "pinnacle"
    ODDS_API = "odds_api"


@dataclass
class TeamRating:
    """Team power rating and Elo data."""
    team_id: str
    team_name: str
    elo_rating: float
    power_rating: float
    offensive_rating: float
    defensive_rating: float
    pace: float
    last_updated: datetime
    season: str
    games_played: int = 0
    home_advantage: float = 2.5  # Points


@dataclass
class PlayerUsage:
    """Player usage and minutes data."""
    player_id: str
    player_name: str
    team_id: str
    position: str
    usage_rate: float  # Percentage of team possessions
    minutes_per_game: float
    points_per_game: float
    rebounds_per_game: float
    assists_per_game: float
    field_goal_pct: float
    three_point_pct: float
    last_10_games_avg: Dict[str, float] = field(default_factory=dict)
    matchup_specific_stats: Dict[str, Dict[str, float]] = field(default_factory=dict)
    last_updated: datetime = field(default_factory=datetime.now)


@dataclass
class InjuryReport:
    """Injury and lineup information."""
    player_id: str
    player_name: str
    team_id: str
    injury_status: str  # "active", "questionable", "doubtful", "out"
    injury_description: str
    minutes_limit: Optional[int] = None
    expected_return: Optional[date] = None
    last_updated: datetime = field(default_factory=datetime.now)
    source: str = "official"


@dataclass
class MarketOdds:
    """Betting market odds from a specific bookmaker."""
    market_id: str
    game_id: str
    market_type: MarketType
    bookmaker: Bookmaker
    american_odds: int
    decimal_odds: float
    implied_probability: float
    line: Optional[float] = None  # For spreads, totals, player props
    player_id: Optional[str] = None  # For player props
    last_updated: datetime = field(default_factory=datetime.now)
    is_live: bool = False


@dataclass
class GameInfo:
    """Complete game information."""
    game_id: str
    home_team: str
    away_team: str
    home_team_id: str
    away_team_id: str
    game_date: datetime
    venue: str
    season: str
    status: str = "scheduled"
    home_team_rating: Optional[TeamRating] = None
    away_team_rating: Optional[TeamRating] = None
    injury_reports: List[InjuryReport] = field(default_factory=list)
    weather_conditions: Optional[Dict[str, Any]] = None


@dataclass
class ModelProjection:
    """Model-generated probability projection."""
    market_id: str
    game_id: str
    market_type: MarketType
    model_probability: float
    confidence_level: float  # 0-100
    edge_percentage: float  # Model prob - market prob
    expected_value: float
    kelly_fraction: float
    reasoning: str
    last_updated: datetime = field(default_factory=datetime.now)


@dataclass
class ParlayLeg:
    """Individual leg of a parlay bet."""
    market_id: str
    market_type: MarketType
    selection: str  # "over", "under", "home", "away", etc.
    american_odds: int
    decimal_odds: float
    model_probability: float
    edge_percentage: float
    correlation_factor: float = 1.0  # 1.0 = independent, <1.0 = correlated


@dataclass
class ParlayCandidate:
    """Complete parlay bet candidate."""
    parlay_id: str
    legs: List[ParlayLeg]
    combined_odds: float
    combined_probability: float
    expected_value: float
    kelly_fraction: float
    correlation_risk: float
    confidence_score: float
    reasoning: str
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class BetTicket:
    """Actual placed bet ticket."""
    ticket_id: str
    bet_type: BetType
    parlay_candidate: Optional[ParlayCandidate]
    single_market: Optional[MarketOdds]
    stake_amount: float
    potential_payout: float
    bookmaker: Bookmaker
    placed_at: datetime
    status: str = "pending"  # "pending", "won", "lost", "cancelled"
    result: Optional[str] = None
    notes: str = ""


@dataclass
class BankrollManager:
    """Bankroll and risk management."""
    total_bankroll: float
    available_bankroll: float
    max_daily_exposure: float
    max_single_bet: float
    max_parlay_stake: float
    current_daily_exposure: float = 0.0
    kelly_fraction_multiplier: float = 0.25  # Fractional Kelly
    last_reset: date = field(default_factory=date.today)


@dataclass
class PerformanceMetrics:
    """Betting performance tracking."""
    total_bets: int = 0
    winning_bets: int = 0
    total_staked: float = 0.0
    total_won: float = 0.0
    roi_percentage: float = 0.0
    hit_rate: float = 0.0
    average_bet_size: float = 0.0
    max_drawdown: float = 0.0
    sharpe_ratio: float = 0.0
    last_updated: datetime = field(default_factory=datetime.now)


class DataManager:
    """Central data management for the betting system."""
    
    def __init__(self):
        self.team_ratings: Dict[str, TeamRating] = {}
        self.player_usage: Dict[str, PlayerUsage] = {}
        self.injury_reports: Dict[str, List[InjuryReport]] = {}
        self.market_odds: Dict[str, List[MarketOdds]] = {}
        self.model_projections: Dict[str, ModelProjection] = {}
        self.parlay_candidates: List[ParlayCandidate] = []
        self.bet_tickets: List[BetTicket] = []
        self.bankroll_manager = BankrollManager(
            total_bankroll=10000.0,
            available_bankroll=10000.0,
            max_daily_exposure=500.0,
            max_single_bet=200.0,
            max_parlay_stake=100.0
        )
        self.performance_metrics = PerformanceMetrics()
    
    def add_team_rating(self, rating: TeamRating):
        """Add or update team rating."""
        self.team_ratings[rating.team_id] = rating
    
    def get_team_rating(self, team_id: str) -> Optional[TeamRating]:
        """Get team rating by ID."""
        return self.team_ratings.get(team_id)
    
    def add_player_usage(self, usage: PlayerUsage):
        """Add or update player usage data."""
        self.player_usage[usage.player_id] = usage
    
    def get_player_usage(self, player_id: str) -> Optional[PlayerUsage]:
        """Get player usage by ID."""
        return self.player_usage.get(player_id)
    
    def add_injury_report(self, injury: InjuryReport):
        """Add injury report."""
        if injury.team_id not in self.injury_reports:
            self.injury_reports[injury.team_id] = []
        self.injury_reports[injury.team_id].append(injury)
    
    def get_team_injuries(self, team_id: str) -> List[InjuryReport]:
        """Get all injuries for a team."""
        return self.injury_reports.get(team_id, [])
    
    def add_market_odds(self, odds: MarketOdds):
        """Add market odds."""
        if odds.market_id not in self.market_odds:
            self.market_odds[odds.market_id] = []
        self.market_odds[odds.market_id].append(odds)
    
    def get_market_odds(self, market_id: str) -> List[MarketOdds]:
        """Get all odds for a market."""
        return self.market_odds.get(market_id, [])
    
    def add_model_projection(self, projection: ModelProjection):
        """Add model projection."""
        self.model_projections[projection.market_id] = projection
    
    def get_model_projection(self, market_id: str) -> Optional[ModelProjection]:
        """Get model projection by market ID."""
        return self.model_projections.get(market_id)
    
    def add_parlay_candidate(self, candidate: ParlayCandidate):
        """Add parlay candidate."""
        self.parlay_candidates.append(candidate)
    
    def get_parlay_candidates(self, min_ev: float = 0.0) -> List[ParlayCandidate]:
        """Get parlay candidates with minimum EV."""
        return [c for c in self.parlay_candidates if c.expected_value >= min_ev]
    
    def add_bet_ticket(self, ticket: BetTicket):
        """Add bet ticket."""
        self.bet_tickets.append(ticket)
        # Update bankroll
        self.bankroll_manager.available_bankroll -= ticket.stake_amount
        self.bankroll_manager.current_daily_exposure += ticket.stake_amount
    
    def update_bet_result(self, ticket_id: str, result: str, payout: float = 0.0):
        """Update bet result and adjust bankroll."""
        for ticket in self.bet_tickets:
            if ticket.ticket_id == ticket_id:
                ticket.status = result
                ticket.result = result
                if result == "won":
                    self.bankroll_manager.available_bankroll += payout
                elif result == "lost":
                    pass  # Already deducted from bankroll
                break
    
    def calculate_performance_metrics(self):
        """Calculate current performance metrics."""
        total_bets = len(self.bet_tickets)
        if total_bets == 0:
            return
        
        winning_bets = len([t for t in self.bet_tickets if t.status == "won"])
        total_staked = sum(t.stake_amount for t in self.bet_tickets)
        total_won = sum(t.potential_payout for t in self.bet_tickets if t.status == "won")
        
        self.performance_metrics.total_bets = total_bets
        self.performance_metrics.winning_bets = winning_bets
        self.performance_metrics.total_staked = total_staked
        self.performance_metrics.total_won = total_won
        self.performance_metrics.hit_rate = (winning_bets / total_bets) * 100 if total_bets > 0 else 0
        self.performance_metrics.roi_percentage = ((total_won - total_staked) / total_staked) * 100 if total_staked > 0 else 0
        self.performance_metrics.average_bet_size = total_staked / total_bets if total_bets > 0 else 0
    
    def save_to_file(self, filename: str):
        """Save all data to JSON file."""
        data = {
            'team_ratings': {k: {
                'team_id': v.team_id,
                'team_name': v.team_name,
                'elo_rating': v.elo_rating,
                'power_rating': v.power_rating,
                'offensive_rating': v.offensive_rating,
                'defensive_rating': v.defensive_rating,
                'pace': v.pace,
                'last_updated': v.last_updated.isoformat(),
                'season': v.season,
                'games_played': v.games_played,
                'home_advantage': v.home_advantage
            } for k, v in self.team_ratings.items()},
            'player_usage': {k: {
                'player_id': v.player_id,
                'player_name': v.player_name,
                'team_id': v.team_id,
                'position': v.position,
                'usage_rate': v.usage_rate,
                'minutes_per_game': v.minutes_per_game,
                'points_per_game': v.points_per_game,
                'rebounds_per_game': v.rebounds_per_game,
                'assists_per_game': v.assists_per_game,
                'field_goal_pct': v.field_goal_pct,
                'three_point_pct': v.three_point_pct,
                'last_10_games_avg': v.last_10_games_avg,
                'matchup_specific_stats': v.matchup_specific_stats,
                'last_updated': v.last_updated.isoformat()
            } for k, v in self.player_usage.items()},
            'bankroll_manager': {
                'total_bankroll': self.bankroll_manager.total_bankroll,
                'available_bankroll': self.bankroll_manager.available_bankroll,
                'max_daily_exposure': self.bankroll_manager.max_daily_exposure,
                'max_single_bet': self.bankroll_manager.max_single_bet,
                'max_parlay_stake': self.bankroll_manager.max_parlay_stake,
                'current_daily_exposure': self.bankroll_manager.current_daily_exposure,
                'kelly_fraction_multiplier': self.bankroll_manager.kelly_fraction_multiplier,
                'last_reset': self.bankroll_manager.last_reset.isoformat()
            },
            'performance_metrics': {
                'total_bets': self.performance_metrics.total_bets,
                'winning_bets': self.performance_metrics.winning_bets,
                'total_staked': self.performance_metrics.total_staked,
                'total_won': self.performance_metrics.total_won,
                'roi_percentage': self.performance_metrics.roi_percentage,
                'hit_rate': self.performance_metrics.hit_rate,
                'average_bet_size': self.performance_metrics.average_bet_size,
                'max_drawdown': self.performance_metrics.max_drawdown,
                'sharpe_ratio': self.performance_metrics.sharpe_ratio,
                'last_updated': self.performance_metrics.last_updated.isoformat()
            }
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_from_file(self, filename: str):
        """Load data from JSON file."""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            # Load team ratings
            for team_id, rating_data in data.get('team_ratings', {}).items():
                rating = TeamRating(
                    team_id=rating_data['team_id'],
                    team_name=rating_data['team_name'],
                    elo_rating=rating_data['elo_rating'],
                    power_rating=rating_data['power_rating'],
                    offensive_rating=rating_data['offensive_rating'],
                    defensive_rating=rating_data['defensive_rating'],
                    pace=rating_data['pace'],
                    last_updated=datetime.fromisoformat(rating_data['last_updated']),
                    season=rating_data['season'],
                    games_played=rating_data['games_played'],
                    home_advantage=rating_data['home_advantage']
                )
                self.team_ratings[team_id] = rating
            
            # Load player usage
            for player_id, usage_data in data.get('player_usage', {}).items():
                usage = PlayerUsage(
                    player_id=usage_data['player_id'],
                    player_name=usage_data['player_name'],
                    team_id=usage_data['team_id'],
                    position=usage_data['position'],
                    usage_rate=usage_data['usage_rate'],
                    minutes_per_game=usage_data['minutes_per_game'],
                    points_per_game=usage_data['points_per_game'],
                    rebounds_per_game=usage_data['rebounds_per_game'],
                    assists_per_game=usage_data['assists_per_game'],
                    field_goal_pct=usage_data['field_goal_pct'],
                    three_point_pct=usage_data['three_point_pct'],
                    last_10_games_avg=usage_data['last_10_games_avg'],
                    matchup_specific_stats=usage_data['matchup_specific_stats'],
                    last_updated=datetime.fromisoformat(usage_data['last_updated'])
                )
                self.player_usage[player_id] = usage
            
            # Load bankroll manager
            if 'bankroll_manager' in data:
                bm_data = data['bankroll_manager']
                self.bankroll_manager = BankrollManager(
                    total_bankroll=bm_data['total_bankroll'],
                    available_bankroll=bm_data['available_bankroll'],
                    max_daily_exposure=bm_data['max_daily_exposure'],
                    max_single_bet=bm_data['max_single_bet'],
                    max_parlay_stake=bm_data['max_parlay_stake'],
                    current_daily_exposure=bm_data['current_daily_exposure'],
                    kelly_fraction_multiplier=bm_data['kelly_fraction_multiplier'],
                    last_reset=datetime.fromisoformat(bm_data['last_reset']).date()
                )
            
            # Load performance metrics
            if 'performance_metrics' in data:
                pm_data = data['performance_metrics']
                self.performance_metrics = PerformanceMetrics(
                    total_bets=pm_data['total_bets'],
                    winning_bets=pm_data['winning_bets'],
                    total_staked=pm_data['total_staked'],
                    total_won=pm_data['total_won'],
                    roi_percentage=pm_data['roi_percentage'],
                    hit_rate=pm_data['hit_rate'],
                    average_bet_size=pm_data['average_bet_size'],
                    max_drawdown=pm_data['max_drawdown'],
                    sharpe_ratio=pm_data['sharpe_ratio'],
                    last_updated=datetime.fromisoformat(pm_data['last_updated'])
                )
                
        except FileNotFoundError:
            print(f"Data file {filename} not found. Starting with fresh data.")
        except Exception as e:
            print(f"Error loading data: {e}")


# Utility functions for odds conversion
def american_to_decimal(american_odds: int) -> float:
    """Convert American odds to decimal odds."""
    if american_odds > 0:
        return 1 + (american_odds / 100)
    else:
        return 1 + (100 / abs(american_odds))


def decimal_to_implied_prob(decimal_odds: float) -> float:
    """Convert decimal odds to implied probability."""
    return 1 / decimal_odds


def calculate_kelly_fraction(probability: float, decimal_odds: float) -> float:
    """Calculate Kelly criterion fraction."""
    b = decimal_odds - 1  # Net odds
    p = probability
    q = 1 - p
    
    if b <= 0:
        return 0.0
    
    kelly = (b * p - q) / b
    return max(0.0, kelly)  # Never bet negative Kelly


def calculate_expected_value(probability: float, decimal_odds: float) -> float:
    """Calculate expected value per $1 bet."""
    return (probability * decimal_odds) - 1


def calculate_parlay_odds(legs: List[ParlayLeg]) -> Tuple[float, float]:
    """Calculate combined odds and probability for parlay."""
    combined_decimal = 1.0
    combined_prob = 1.0
    
    for leg in legs:
        combined_decimal *= leg.decimal_odds
        combined_prob *= leg.model_probability * leg.correlation_factor
    
    return combined_decimal, combined_prob

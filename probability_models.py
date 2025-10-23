"""
Professional Sports Betting System - Probability Models
Implements sophisticated probability calculation models for all betting markets with edge detection.
"""

import math
import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import numpy as np

from models import (
    TeamRating, PlayerUsage, InjuryReport, MarketOdds, GameInfo, 
    ModelProjection, MarketType, american_to_decimal, decimal_to_implied_prob,
    calculate_expected_value, calculate_kelly_fraction
)


@dataclass
class ModelParameters:
    """Configuration parameters for probability models."""
    # Team rating weights
    elo_weight: float = 0.4
    power_rating_weight: float = 0.3
    recent_form_weight: float = 0.2
    matchup_history_weight: float = 0.1
    
    # Situational adjustments
    home_advantage: float = 2.5
    rest_advantage: float = 1.0
    travel_penalty: float = 1.5
    back_to_back_penalty: float = 2.0
    
    # Player prop adjustments
    usage_rate_weight: float = 0.4
    matchup_weight: float = 0.3
    recent_form_weight: float = 0.2
    injury_adjustment: float = 0.1
    
    # Confidence thresholds
    min_confidence: float = 60.0
    high_confidence: float = 80.0
    min_edge_threshold: float = 3.0  # 3% edge minimum


class ProbabilityCalculator:
    """Main probability calculation engine."""
    
    def __init__(self, parameters: ModelParameters = None):
        self.parameters = parameters or ModelParameters()
        self.matchup_history = {}
        self.recent_form_cache = {}
    
    def calculate_moneyline_probability(self, game: GameInfo, home_rating: TeamRating, 
                                      away_rating: TeamRating) -> Tuple[float, float]:
        """Calculate moneyline probabilities for home and away teams."""
        
        # Base rating difference
        rating_diff = home_rating.power_rating - away_rating.power_rating
        
        # Add home advantage
        rating_diff += self.parameters.home_advantage
        
        # Add situational adjustments
        rating_diff += self._calculate_situational_adjustment(game, home_rating, away_rating)
        
        # Convert rating difference to probability
        # Using logistic function: P = 1 / (1 + e^(-k * diff))
        k = 0.1  # Sensitivity parameter
        home_prob = 1 / (1 + math.exp(-k * rating_diff))
        away_prob = 1 - home_prob
        
        return home_prob, away_prob
    
    def calculate_spread_probability(self, game: GameInfo, home_rating: TeamRating, 
                                   away_rating: TeamRating, spread_line: float) -> float:
        """Calculate probability of covering the spread."""
        
        # Calculate expected margin
        rating_diff = home_rating.power_rating - away_rating.power_rating
        rating_diff += self.parameters.home_advantage
        rating_diff += self._calculate_situational_adjustment(game, home_rating, away_rating)
        
        # Calculate probability of covering
        # Assuming normal distribution with standard deviation of 12 points
        std_dev = 12.0
        z_score = (rating_diff - spread_line) / std_dev
        cover_prob = 0.5 * (1 + math.erf(z_score / math.sqrt(2)))
        
        return cover_prob
    
    def calculate_total_probability(self, game: GameInfo, home_rating: TeamRating, 
                                  away_rating: TeamRating, total_line: float) -> float:
        """Calculate probability of going over the total."""
        
        # Calculate expected total
        expected_total = (home_rating.offensive_rating + away_rating.offensive_rating) / 2
        expected_total += (home_rating.pace + away_rating.pace) / 2 * 0.1  # Pace adjustment
        
        # Situational adjustments
        expected_total += self._calculate_total_adjustments(game, home_rating, away_rating)
        
        # Calculate probability of going over
        std_dev = 15.0  # Standard deviation for totals
        z_score = (expected_total - total_line) / std_dev
        over_prob = 0.5 * (1 + math.erf(z_score / math.sqrt(2)))
        
        return over_prob
    
    def calculate_player_prop_probability(self, player: PlayerUsage, opponent_rating: TeamRating,
                                        prop_type: MarketType, line: float, 
                                        injury_status: Optional[InjuryReport] = None) -> float:
        """Calculate probability for player props."""
        
        # Base projection from usage and stats
        if prop_type == MarketType.PLAYER_POINTS:
            base_projection = player.points_per_game
        elif prop_type == MarketType.PLAYER_REBOUNDS:
            base_projection = player.rebounds_per_game
        elif prop_type == MarketType.PLAYER_ASSISTS:
            base_projection = player.assists_per_game
        else:
            base_projection = 0.0
        
        # Adjust for usage rate
        usage_adjustment = (player.usage_rate - 20.0) * 0.1  # 20% is average usage
        base_projection += usage_adjustment
        
        # Adjust for opponent defense
        if prop_type == MarketType.PLAYER_POINTS:
            defense_adjustment = (100 - opponent_rating.defensive_rating) * 0.05
            base_projection += defense_adjustment
        
        # Adjust for recent form
        recent_form_adjustment = self._calculate_recent_form_adjustment(player)
        base_projection += recent_form_adjustment
        
        # Adjust for matchup history
        matchup_adjustment = self._calculate_matchup_adjustment(player, opponent_rating)
        base_projection += matchup_adjustment
        
        # Adjust for injury
        if injury_status:
            injury_adjustment = self._calculate_injury_adjustment(injury_status, prop_type)
            base_projection *= injury_adjustment
        
        # Calculate probability of going over
        std_dev = self._get_prop_std_dev(prop_type)
        z_score = (base_projection - line) / std_dev
        over_prob = 0.5 * (1 + math.erf(z_score / math.sqrt(2)))
        
        return over_prob
    
    def _calculate_situational_adjustment(self, game: GameInfo, home_rating: TeamRating, 
                                        away_rating: TeamRating) -> float:
        """Calculate situational adjustments (rest, travel, etc.)."""
        adjustment = 0.0
        
        # Rest advantage (simplified - would need actual rest data)
        # Assume home team has rest advantage
        adjustment += self.parameters.rest_advantage
        
        # Travel penalty (simplified)
        # Assume away team has travel penalty
        adjustment -= self.parameters.travel_penalty
        
        return adjustment
    
    def _calculate_total_adjustments(self, game: GameInfo, home_rating: TeamRating, 
                                   away_rating: TeamRating) -> float:
        """Calculate adjustments for total scoring."""
        adjustment = 0.0
        
        # Pace adjustments
        pace_diff = abs(home_rating.pace - away_rating.pace)
        if pace_diff > 5:  # High pace difference
            adjustment += 2.0
        
        # Defensive rating adjustments
        avg_defense = (home_rating.defensive_rating + away_rating.defensive_rating) / 2
        if avg_defense < 105:  # Good defenses
            adjustment -= 3.0
        elif avg_defense > 115:  # Poor defenses
            adjustment += 3.0
        
        return adjustment
    
    def _calculate_recent_form_adjustment(self, player: PlayerUsage) -> float:
        """Calculate adjustment based on recent form."""
        if not player.last_10_games_avg:
            return 0.0
        
        # Compare last 10 games to season average
        recent_avg = player.last_10_games_avg.get('points_per_game', player.points_per_game)
        season_avg = player.points_per_game
        
        form_adjustment = (recent_avg - season_avg) * 0.5
        return form_adjustment
    
    def _calculate_matchup_adjustment(self, player: PlayerUsage, opponent_rating: TeamRating) -> float:
        """Calculate adjustment based on matchup history."""
        # This would use historical matchup data
        # For now, return 0
        return 0.0
    
    def _calculate_injury_adjustment(self, injury: InjuryReport, prop_type: MarketType) -> float:
        """Calculate adjustment based on injury status."""
        if injury.injury_status == "active":
            return 1.0
        elif injury.injury_status == "questionable":
            return 0.85
        elif injury.injury_status == "doubtful":
            return 0.70
        elif injury.injury_status == "out":
            return 0.0
        
        # Minutes limit adjustment
        if injury.minutes_limit:
            if prop_type in [MarketType.PLAYER_POINTS, MarketType.PLAYER_REBOUNDS, MarketType.PLAYER_ASSISTS]:
                # Reduce projection based on minutes limit
                minutes_factor = injury.minutes_limit / 36.0  # Assume 36 minutes is full
                return max(0.5, minutes_factor)
        
        return 1.0
    
    def _get_prop_std_dev(self, prop_type: MarketType) -> float:
        """Get standard deviation for different prop types."""
        std_devs = {
            MarketType.PLAYER_POINTS: 4.0,
            MarketType.PLAYER_REBOUNDS: 2.5,
            MarketType.PLAYER_ASSISTS: 2.0,
            MarketType.PLAYER_PRA: 6.0,
            MarketType.PLAYER_THREES: 1.5,
            MarketType.PLAYER_BLOCKS: 1.0,
            MarketType.PLAYER_STEALS: 1.0
        }
        return std_devs.get(prop_type, 3.0)


class EdgeDetector:
    """Detect betting edges by comparing model probabilities to market odds."""
    
    def __init__(self, calculator: ProbabilityCalculator):
        self.calculator = calculator
    
    def detect_edge(self, market_odds: MarketOdds, model_probability: float) -> ModelProjection:
        """Detect edge for a specific market."""
        
        # Calculate edge percentage
        market_prob = market_odds.implied_probability
        edge_percentage = (model_probability - market_prob) * 100
        
        # Calculate expected value
        expected_value = calculate_expected_value(model_probability, market_odds.decimal_odds)
        
        # Calculate Kelly fraction
        kelly_fraction = calculate_kelly_fraction(model_probability, market_odds.decimal_odds)
        
        # Determine confidence level
        confidence = self._calculate_confidence(model_probability, edge_percentage, market_odds)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(market_odds, model_probability, edge_percentage)
        
        return ModelProjection(
            market_id=market_odds.market_id,
            game_id=market_odds.game_id,
            market_type=market_odds.market_type,
            model_probability=model_probability,
            confidence_level=confidence,
            edge_percentage=edge_percentage,
            expected_value=expected_value,
            kelly_fraction=kelly_fraction,
            reasoning=reasoning
        )
    
    def _calculate_confidence(self, model_prob: float, edge_percentage: float, 
                            market_odds: MarketOdds) -> float:
        """Calculate confidence level for the projection."""
        base_confidence = 70.0  # Base confidence
        
        # Adjust for edge size
        if abs(edge_percentage) > 10:
            base_confidence += 15
        elif abs(edge_percentage) > 5:
            base_confidence += 10
        elif abs(edge_percentage) > 3:
            base_confidence += 5
        
        # Adjust for market type
        if market_odds.market_type in [MarketType.MONEYLINE, MarketType.SPREAD, MarketType.TOTAL]:
            base_confidence += 10  # More reliable markets
        elif market_odds.market_type in [MarketType.PLAYER_POINTS, MarketType.PLAYER_REBOUNDS, MarketType.PLAYER_ASSISTS]:
            base_confidence += 5  # Moderately reliable
        
        # Adjust for probability extremes
        if model_prob < 0.1 or model_prob > 0.9:
            base_confidence -= 10  # Less confident in extremes
        
        return min(100.0, max(0.0, base_confidence))
    
    def _generate_reasoning(self, market_odds: MarketOdds, model_prob: float, 
                          edge_percentage: float) -> str:
        """Generate reasoning for the projection."""
        market_prob = market_odds.implied_probability
        
        if edge_percentage > 0:
            direction = "over" if market_odds.market_type in [MarketType.TOTAL, MarketType.PLAYER_POINTS, 
                                                             MarketType.PLAYER_REBOUNDS, MarketType.PLAYER_ASSISTS] else "favorite"
            reasoning = f"Model shows {model_prob:.1%} probability vs market {market_prob:.1%} ({edge_percentage:+.1f}% edge). "
            reasoning += f"Recommend {direction} based on statistical advantage."
        else:
            direction = "under" if market_odds.market_type in [MarketType.TOTAL, MarketType.PLAYER_POINTS, 
                                                              MarketType.PLAYER_REBOUNDS, MarketType.PLAYER_ASSISTS] else "underdog"
            reasoning = f"Model shows {model_prob:.1%} probability vs market {market_prob:.1%} ({edge_percentage:+.1f}% edge). "
            reasoning += f"Recommend {direction} based on statistical advantage."
        
        return reasoning


class ModelValidator:
    """Validate and calibrate model performance."""
    
    def __init__(self):
        self.validation_results = {}
        self.calibration_data = {}
    
    def validate_projection(self, projection: ModelProjection, actual_result: bool) -> Dict:
        """Validate a single projection against actual result."""
        validation = {
            'projection_id': projection.market_id,
            'predicted_probability': projection.model_probability,
            'actual_result': actual_result,
            'confidence': projection.confidence_level,
            'edge': projection.edge_percentage,
            'expected_value': projection.expected_value,
            'validation_timestamp': datetime.now()
        }
        
        # Calculate accuracy
        predicted_outcome = projection.model_probability > 0.5
        validation['accurate'] = predicted_outcome == actual_result
        
        # Calculate calibration error
        validation['calibration_error'] = abs(projection.model_probability - (1.0 if actual_result else 0.0))
        
        return validation
    
    def update_calibration(self, market_type: MarketType, validation_results: List[Dict]):
        """Update calibration data for a market type."""
        if market_type not in self.calibration_data:
            self.calibration_data[market_type] = {
                'total_predictions': 0,
                'accurate_predictions': 0,
                'total_calibration_error': 0.0,
                'confidence_bins': {}
            }
        
        calibration = self.calibration_data[market_type]
        
        for result in validation_results:
            calibration['total_predictions'] += 1
            if result['accurate']:
                calibration['accurate_predictions'] += 1
            
            calibration['total_calibration_error'] += result['calibration_error']
            
            # Bin by confidence level
            confidence_bin = int(result['confidence'] // 10) * 10
            if confidence_bin not in calibration['confidence_bins']:
                calibration['confidence_bins'][confidence_bin] = {'total': 0, 'accurate': 0}
            
            calibration['confidence_bins'][confidence_bin]['total'] += 1
            if result['accurate']:
                calibration['confidence_bins'][confidence_bin]['accurate'] += 1
    
    def get_calibration_report(self) -> Dict:
        """Generate calibration report."""
        report = {}
        
        for market_type, data in self.calibration_data.items():
            if data['total_predictions'] == 0:
                continue
            
            accuracy = data['accurate_predictions'] / data['total_predictions']
            avg_calibration_error = data['total_calibration_error'] / data['total_predictions']
            
            report[market_type.value] = {
                'total_predictions': data['total_predictions'],
                'accuracy': accuracy,
                'average_calibration_error': avg_calibration_error,
                'confidence_bins': {}
            }
            
            # Calculate accuracy by confidence bin
            for bin_level, bin_data in data['confidence_bins'].items():
                if bin_data['total'] > 0:
                    bin_accuracy = bin_data['accurate'] / bin_data['total']
                    report[market_type.value]['confidence_bins'][bin_level] = {
                        'total': bin_data['total'],
                        'accuracy': bin_accuracy
                    }
        
        return report


class ModelEnsemble:
    """Ensemble of multiple models for improved accuracy."""
    
    def __init__(self):
        self.models = []
        self.weights = []
    
    def add_model(self, model: ProbabilityCalculator, weight: float = 1.0):
        """Add a model to the ensemble."""
        self.models.append(model)
        self.weights.append(weight)
        
        # Normalize weights
        total_weight = sum(self.weights)
        self.weights = [w / total_weight for w in self.weights]
    
    def predict_moneyline(self, game: GameInfo, home_rating: TeamRating, 
                         away_rating: TeamRating) -> Tuple[float, float]:
        """Ensemble prediction for moneyline."""
        home_probs = []
        away_probs = []
        
        for model, weight in zip(self.models, self.weights):
            home_prob, away_prob = model.calculate_moneyline_probability(game, home_rating, away_rating)
            home_probs.append(home_prob * weight)
            away_probs.append(away_prob * weight)
        
        ensemble_home_prob = sum(home_probs)
        ensemble_away_prob = sum(away_probs)
        
        return ensemble_home_prob, ensemble_away_prob
    
    def predict_spread(self, game: GameInfo, home_rating: TeamRating, 
                      away_rating: TeamRating, spread_line: float) -> float:
        """Ensemble prediction for spread."""
        cover_probs = []
        
        for model, weight in zip(self.models, self.weights):
            cover_prob = model.calculate_spread_probability(game, home_rating, away_rating, spread_line)
            cover_probs.append(cover_prob * weight)
        
        return sum(cover_probs)
    
    def predict_total(self, game: GameInfo, home_rating: TeamRating, 
                     away_rating: TeamRating, total_line: float) -> float:
        """Ensemble prediction for total."""
        over_probs = []
        
        for model, weight in zip(self.models, self.weights):
            over_prob = model.calculate_total_probability(game, home_rating, away_rating, total_line)
            over_probs.append(over_prob * weight)
        
        return sum(over_probs)


# Example usage
if __name__ == "__main__":
    # Create model components
    calculator = ProbabilityCalculator()
    edge_detector = EdgeDetector(calculator)
    validator = ModelValidator()
    
    # Example team ratings
    home_rating = TeamRating(
        team_id="1610612744",
        team_name="Golden State Warriors",
        elo_rating=1600.0,
        power_rating=110.5,
        offensive_rating=115.2,
        defensive_rating=108.7,
        pace=102.3,
        last_updated=datetime.now(),
        season="2024-25"
    )
    
    away_rating = TeamRating(
        team_id="1610612747",
        team_name="Los Angeles Lakers",
        elo_rating=1550.0,
        power_rating=108.2,
        offensive_rating=112.8,
        defensive_rating=110.5,
        pace=98.7,
        last_updated=datetime.now(),
        season="2024-25"
    )
    
    # Example game
    game = GameInfo(
        game_id="test_game",
        home_team="Golden State Warriors",
        away_team="Los Angeles Lakers",
        home_team_id="1610612744",
        away_team_id="1610612747",
        game_date=datetime.now(),
        venue="Chase Center",
        season="2024-25"
    )
    
    # Calculate probabilities
    home_prob, away_prob = calculator.calculate_moneyline_probability(game, home_rating, away_rating)
    print(f"Moneyline probabilities - Home: {home_prob:.1%}, Away: {away_prob:.1%}")
    
    spread_prob = calculator.calculate_spread_probability(game, home_rating, away_rating, -3.5)
    print(f"Spread cover probability: {spread_prob:.1%}")
    
    total_prob = calculator.calculate_total_probability(game, home_rating, away_rating, 225.5)
    print(f"Total over probability: {total_prob:.1%}")
    
    # Example market odds
    market_odds = MarketOdds(
        market_id="test_market",
        game_id="test_game",
        market_type=MarketType.MONEYLINE,
        bookmaker=Bookmaker.FANDUEL,
        american_odds=-110,
        decimal_odds=1.909,
        implied_probability=0.524
    )
    
    # Detect edge
    projection = edge_detector.detect_edge(market_odds, home_prob)
    print(f"Edge detection: {projection.edge_percentage:+.1f}% edge, {projection.confidence_level:.0f}% confidence")
    print(f"Expected value: {projection.expected_value:+.3f}")
    print(f"Kelly fraction: {projection.kelly_fraction:.3f}")
    print(f"Reasoning: {projection.reasoning}")

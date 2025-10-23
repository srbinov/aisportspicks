"""
Professional Sports Betting System - Parlay Engine
Advanced parlay assembly with correlation detection and EV optimization.
"""

import itertools
import math
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Set
from dataclasses import dataclass
import json

from models import (
    MarketOdds, ModelProjection, ParlayLeg, ParlayCandidate, 
    MarketType, BetType, calculate_expected_value, calculate_kelly_fraction
)


@dataclass
class CorrelationMatrix:
    """Correlation data between different markets and games."""
    correlations: Dict[str, Dict[str, float]] = None  # market_id -> market_id -> correlation
    
    def __post_init__(self):
        if self.correlations is None:
            self.correlations = {}
    
    def get_correlation(self, market_id_1: str, market_id_2: str) -> float:
        """Get correlation between two markets."""
        if market_id_1 not in self.correlations:
            return 1.0  # Assume independent if no data
        
        return self.correlations[market_id_1].get(market_id_2, 1.0)
    
    def set_correlation(self, market_id_1: str, market_id_2: str, correlation: float):
        """Set correlation between two markets."""
        if market_id_1 not in self.correlations:
            self.correlations[market_id_1] = {}
        if market_id_2 not in self.correlations:
            self.correlations[market_id_2] = {}
        
        self.correlations[market_id_1][market_id_2] = correlation
        self.correlations[market_id_2][market_id_1] = correlation  # Symmetric


class CorrelationDetector:
    """Detect correlations between betting markets."""
    
    def __init__(self):
        self.correlation_matrix = CorrelationMatrix()
        self.historical_data = {}
        self.correlation_rules = self._setup_correlation_rules()
    
    def _setup_correlation_rules(self) -> Dict[str, float]:
        """Setup known correlation rules."""
        return {
            # Same game correlations
            'same_game_team_total_player_points': 0.7,
            'same_game_team_total_player_rebounds': 0.6,
            'same_game_team_total_player_assists': 0.5,
            'same_game_spread_total': 0.3,
            'same_game_moneyline_spread': 0.8,
            
            # Cross-game correlations
            'different_games_same_team': 0.2,
            'different_games_same_player': 0.1,
            
            # Market type correlations
            'player_points_rebounds': 0.4,
            'player_points_assists': 0.3,
            'player_rebounds_assists': 0.2,
        }
    
    def detect_correlation(self, leg1: ParlayLeg, leg2: ParlayLeg, 
                          game_info: Dict[str, any]) -> float:
        """Detect correlation between two parlay legs."""
        
        # Check if same game
        game1 = game_info.get(leg1.market_id, {}).get('game_id')
        game2 = game_info.get(leg2.market_id, {}).get('game_id')
        
        if game1 == game2:
            return self._calculate_same_game_correlation(leg1, leg2)
        else:
            return self._calculate_cross_game_correlation(leg1, leg2)
    
    def _calculate_same_game_correlation(self, leg1: ParlayLeg, leg2: ParlayLeg) -> float:
        """Calculate correlation for same game markets."""
        
        # Team total + Player prop correlations
        if (leg1.market_type in [MarketType.TOTAL] and 
            leg2.market_type in [MarketType.PLAYER_POINTS, MarketType.PLAYER_REBOUNDS, MarketType.PLAYER_ASSISTS]):
            return self.correlation_rules['same_game_team_total_player_points']
        
        # Moneyline + Spread correlation
        if (leg1.market_type == MarketType.MONEYLINE and leg2.market_type == MarketType.SPREAD):
            return self.correlation_rules['same_game_moneyline_spread']
        
        # Spread + Total correlation
        if (leg1.market_type == MarketType.SPREAD and leg2.market_type == MarketType.TOTAL):
            return self.correlation_rules['same_game_spread_total']
        
        # Player prop correlations
        if (leg1.market_type in [MarketType.PLAYER_POINTS, MarketType.PLAYER_REBOUNDS, MarketType.PLAYER_ASSISTS] and
            leg2.market_type in [MarketType.PLAYER_POINTS, MarketType.PLAYER_REBOUNDS, MarketType.PLAYER_ASSISTS]):
            
            if leg1.market_type == MarketType.PLAYER_POINTS and leg2.market_type == MarketType.PLAYER_REBOUNDS:
                return self.correlation_rules['player_points_rebounds']
            elif leg1.market_type == MarketType.PLAYER_POINTS and leg2.market_type == MarketType.PLAYER_ASSISTS:
                return self.correlation_rules['player_points_assists']
            elif leg1.market_type == MarketType.PLAYER_REBOUNDS and leg2.market_type == MarketType.PLAYER_ASSISTS:
                return self.correlation_rules['player_rebounds_assists']
        
        # Default same game correlation
        return 0.3
    
    def _calculate_cross_game_correlation(self, leg1: ParlayLeg, leg2: ParlayLeg) -> float:
        """Calculate correlation for different game markets."""
        
        # Same team in different games
        # This would require team identification from market data
        # For now, return low correlation
        return 0.1
    
    def update_correlation_matrix(self, market_id_1: str, market_id_2: str, correlation: float):
        """Update correlation matrix with new data."""
        self.correlation_matrix.set_correlation(market_id_1, market_id_2, correlation)


class ParlayBuilder:
    """Build optimized parlay combinations."""
    
    def __init__(self, correlation_detector: CorrelationDetector):
        self.correlation_detector = correlation_detector
        self.max_legs = 3  # Maximum legs in a parlay
        self.min_edge_per_leg = 2.0  # Minimum edge per leg
        self.min_combined_ev = 0.05  # Minimum combined EV
    
    def build_parlay_candidates(self, projections: List[ModelProjection], 
                               market_odds: List[MarketOdds]) -> List[ParlayCandidate]:
        """Build parlay candidates from projections and odds."""
        
        candidates = []
        
        # Filter projections with sufficient edge
        strong_projections = [
            p for p in projections 
            if p.edge_percentage >= self.min_edge_per_leg and p.confidence_level >= 60
        ]
        
        if len(strong_projections) < 2:
            return candidates
        
        # Create parlay legs
        legs = self._create_parlay_legs(strong_projections, market_odds)
        
        # Generate parlay combinations
        for leg_count in range(2, min(self.max_legs + 1, len(legs) + 1)):
            combinations = itertools.combinations(legs, leg_count)
            
            for combo in combinations:
                candidate = self._evaluate_parlay_combination(combo)
                if candidate and candidate.expected_value >= self.min_combined_ev:
                    candidates.append(candidate)
        
        # Sort by expected value
        candidates.sort(key=lambda x: x.expected_value, reverse=True)
        
        return candidates[:20]  # Return top 20 candidates
    
    def _create_parlay_legs(self, projections: List[ModelProjection], 
                           market_odds: List[MarketOdds]) -> List[ParlayLeg]:
        """Create parlay legs from projections."""
        legs = []
        
        # Create odds lookup
        odds_lookup = {odds.market_id: odds for odds in market_odds}
        
        for projection in projections:
            if projection.market_id not in odds_lookup:
                continue
            
            odds = odds_lookup[projection.market_id]
            
            # Determine selection based on edge
            if projection.edge_percentage > 0:
                selection = self._get_selection_for_edge(projection.market_type, True)
            else:
                selection = self._get_selection_for_edge(projection.market_type, False)
            
            leg = ParlayLeg(
                market_id=projection.market_id,
                market_type=projection.market_type,
                selection=selection,
                american_odds=odds.american_odds,
                decimal_odds=odds.decimal_odds,
                model_probability=projection.model_probability,
                edge_percentage=projection.edge_percentage
            )
            
            legs.append(leg)
        
        return legs
    
    def _get_selection_for_edge(self, market_type: MarketType, positive_edge: bool) -> str:
        """Get selection string based on market type and edge direction."""
        if market_type == MarketType.MONEYLINE:
            return "home" if positive_edge else "away"
        elif market_type == MarketType.SPREAD:
            return "home" if positive_edge else "away"
        elif market_type in [MarketType.TOTAL, MarketType.PLAYER_POINTS, 
                           MarketType.PLAYER_REBOUNDS, MarketType.PLAYER_ASSISTS]:
            return "over" if positive_edge else "under"
        else:
            return "yes" if positive_edge else "no"
    
    def _evaluate_parlay_combination(self, legs: Tuple[ParlayLeg, ...]) -> Optional[ParlayCandidate]:
        """Evaluate a parlay combination."""
        if len(legs) < 2:
            return None
        
        # Calculate combined odds
        combined_decimal = 1.0
        for leg in legs:
            combined_decimal *= leg.decimal_odds
        
        # Calculate combined probability with correlations
        combined_prob = self._calculate_correlated_probability(legs)
        
        # Calculate expected value
        expected_value = calculate_expected_value(combined_prob, combined_decimal)
        
        # Calculate Kelly fraction
        kelly_fraction = calculate_kelly_fraction(combined_prob, combined_decimal)
        
        # Calculate correlation risk
        correlation_risk = self._calculate_correlation_risk(legs)
        
        # Calculate confidence score
        confidence_score = self._calculate_confidence_score(legs, correlation_risk)
        
        # Generate reasoning
        reasoning = self._generate_parlay_reasoning(legs, expected_value, correlation_risk)
        
        return ParlayCandidate(
            parlay_id=f"parlay_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(legs)}leg",
            legs=list(legs),
            combined_odds=combined_decimal,
            combined_probability=combined_prob,
            expected_value=expected_value,
            kelly_fraction=kelly_fraction,
            correlation_risk=correlation_risk,
            confidence_score=confidence_score,
            reasoning=reasoning
        )
    
    def _calculate_correlated_probability(self, legs: List[ParlayLeg]) -> float:
        """Calculate probability accounting for correlations."""
        if len(legs) == 1:
            return legs[0].model_probability
        
        # Start with independent probability
        independent_prob = 1.0
        for leg in legs:
            independent_prob *= leg.model_probability
        
        # Apply correlation adjustments
        correlation_adjustment = 1.0
        for i in range(len(legs)):
            for j in range(i + 1, len(legs)):
                correlation = self.correlation_detector.correlation_matrix.get_correlation(
                    legs[i].market_id, legs[j].market_id
                )
                
                # Adjust probability based on correlation
                if correlation < 1.0:  # Positive correlation
                    correlation_adjustment *= (1.0 + (1.0 - correlation) * 0.1)
                elif correlation > 1.0:  # Negative correlation
                    correlation_adjustment *= (1.0 - (correlation - 1.0) * 0.1)
        
        return min(1.0, independent_prob * correlation_adjustment)
    
    def _calculate_correlation_risk(self, legs: List[ParlayLeg]) -> float:
        """Calculate correlation risk score (0-1, higher is riskier)."""
        if len(legs) < 2:
            return 0.0
        
        total_correlation = 0.0
        correlation_pairs = 0
        
        for i in range(len(legs)):
            for j in range(i + 1, len(legs)):
                correlation = self.correlation_detector.correlation_matrix.get_correlation(
                    legs[i].market_id, legs[j].market_id
                )
                total_correlation += abs(correlation - 1.0)  # Distance from independence
                correlation_pairs += 1
        
        if correlation_pairs == 0:
            return 0.0
        
        avg_correlation_deviation = total_correlation / correlation_pairs
        return min(1.0, avg_correlation_deviation)
    
    def _calculate_confidence_score(self, legs: List[ParlayLeg], correlation_risk: float) -> float:
        """Calculate overall confidence score for the parlay."""
        if not legs:
            return 0.0
        
        # Average confidence from individual legs
        avg_leg_confidence = sum(leg.model_probability for leg in legs) / len(legs)
        
        # Adjust for correlation risk
        confidence_adjustment = 1.0 - (correlation_risk * 0.3)
        
        # Adjust for number of legs (more legs = lower confidence)
        leg_count_adjustment = 1.0 - ((len(legs) - 2) * 0.1)
        
        final_confidence = avg_leg_confidence * confidence_adjustment * leg_count_adjustment
        return max(0.0, min(1.0, final_confidence))
    
    def _generate_parlay_reasoning(self, legs: List[ParlayLeg], expected_value: float, 
                                  correlation_risk: float) -> str:
        """Generate reasoning for the parlay."""
        reasoning = f"Parlay with {len(legs)} legs, EV: {expected_value:+.3f}. "
        
        # Add leg descriptions
        leg_descriptions = []
        for leg in legs:
            leg_desc = f"{leg.market_type.value} {leg.selection}"
            leg_descriptions.append(leg_desc)
        
        reasoning += f"Legs: {', '.join(leg_descriptions)}. "
        
        # Add correlation warning if needed
        if correlation_risk > 0.3:
            reasoning += f"WARNING: High correlation risk ({correlation_risk:.2f}). "
        
        # Add EV assessment
        if expected_value > 0.1:
            reasoning += "Strong positive EV opportunity."
        elif expected_value > 0.05:
            reasoning += "Moderate positive EV opportunity."
        else:
            reasoning += "Low positive EV opportunity."
        
        return reasoning


class ParlayOptimizer:
    """Optimize parlay selection and sizing."""
    
    def __init__(self, bankroll: float, max_parlay_stake: float):
        self.bankroll = bankroll
        self.max_parlay_stake = max_parlay_stake
        self.kelly_multiplier = 0.25  # Fractional Kelly
    
    def optimize_parlay_selection(self, candidates: List[ParlayCandidate]) -> List[ParlayCandidate]:
        """Optimize parlay selection based on risk-adjusted returns."""
        
        # Filter candidates by minimum requirements
        filtered_candidates = [
            c for c in candidates
            if c.expected_value > 0.05 and c.confidence_score > 0.6
        ]
        
        # Sort by risk-adjusted return
        filtered_candidates.sort(
            key=lambda x: x.expected_value / (1.0 + x.correlation_risk),
            reverse=True
        )
        
        # Select top candidates with diversification
        selected_candidates = []
        used_markets = set()
        
        for candidate in filtered_candidates:
            # Check for market overlap
            candidate_markets = {leg.market_id for leg in candidate.legs}
            if not candidate_markets.intersection(used_markets):
                selected_candidates.append(candidate)
                used_markets.update(candidate_markets)
                
                # Limit number of parlays
                if len(selected_candidates) >= 5:
                    break
        
        return selected_candidates
    
    def calculate_optimal_stakes(self, candidates: List[ParlayCandidate]) -> Dict[str, float]:
        """Calculate optimal stakes for parlay candidates."""
        stakes = {}
        
        for candidate in candidates:
            # Calculate Kelly stake
            kelly_stake = candidate.kelly_fraction * self.bankroll * self.kelly_multiplier
            
            # Apply constraints
            optimal_stake = min(kelly_stake, self.max_parlay_stake)
            optimal_stake = max(optimal_stake, 10.0)  # Minimum stake
            
            stakes[candidate.parlay_id] = optimal_stake
        
        return stakes
    
    def calculate_portfolio_metrics(self, candidates: List[ParlayCandidate], 
                                  stakes: Dict[str, float]) -> Dict:
        """Calculate portfolio-level metrics."""
        total_stake = sum(stakes.values())
        weighted_ev = sum(
            candidate.expected_value * stakes[candidate.parlay_id]
            for candidate in candidates
        )
        
        # Calculate portfolio variance (simplified)
        portfolio_variance = sum(
            (candidate.correlation_risk * stakes[candidate.parlay_id]) ** 2
            for candidate in candidates
        )
        
        return {
            'total_stake': total_stake,
            'total_ev': weighted_ev,
            'portfolio_variance': portfolio_variance,
            'sharpe_ratio': weighted_ev / (portfolio_variance ** 0.5) if portfolio_variance > 0 else 0,
            'max_drawdown_risk': max(candidate.correlation_risk for candidate in candidates)
        }


class ParlayValidator:
    """Validate parlay rules and constraints."""
    
    def __init__(self):
        self.bookmaker_rules = self._setup_bookmaker_rules()
    
    def _setup_bookmaker_rules(self) -> Dict[str, Dict]:
        """Setup bookmaker-specific rules."""
        return {
            'fanduel': {
                'max_legs': 10,
                'min_legs': 2,
                'allowed_correlations': ['different_games'],
                'max_stake': 10000,
                'min_stake': 1
            },
            'draftkings': {
                'max_legs': 12,
                'min_legs': 2,
                'allowed_correlations': ['different_games'],
                'max_stake': 10000,
                'min_stake': 1
            },
            'betmgm': {
                'max_legs': 8,
                'min_legs': 2,
                'allowed_correlations': ['different_games'],
                'max_stake': 5000,
                'min_stake': 1
            }
        }
    
    def validate_parlay(self, candidate: ParlayCandidate, bookmaker: str) -> Tuple[bool, str]:
        """Validate parlay against bookmaker rules."""
        rules = self.bookmaker_rules.get(bookmaker, {})
        
        # Check leg count
        if len(candidate.legs) > rules.get('max_legs', 10):
            return False, f"Too many legs: {len(candidate.legs)} > {rules.get('max_legs', 10)}"
        
        if len(candidate.legs) < rules.get('min_legs', 2):
            return False, f"Too few legs: {len(candidate.legs)} < {rules.get('min_legs', 2)}"
        
        # Check for correlated legs
        if candidate.correlation_risk > 0.5:
            return False, f"High correlation risk: {candidate.correlation_risk:.2f}"
        
        # Check EV
        if candidate.expected_value < 0:
            return False, f"Negative EV: {candidate.expected_value:.3f}"
        
        return True, "Valid parlay"
    
    def get_bookmaker_recommendations(self, candidates: List[ParlayCandidate]) -> Dict[str, List[ParlayCandidate]]:
        """Get bookmaker-specific recommendations."""
        recommendations = {}
        
        for bookmaker in self.bookmaker_rules.keys():
            valid_candidates = []
            
            for candidate in candidates:
                is_valid, _ = self.validate_parlay(candidate, bookmaker)
                if is_valid:
                    valid_candidates.append(candidate)
            
            # Sort by EV and take top 3
            valid_candidates.sort(key=lambda x: x.expected_value, reverse=True)
            recommendations[bookmaker] = valid_candidates[:3]
        
        return recommendations


# Example usage
if __name__ == "__main__":
    # Create components
    correlation_detector = CorrelationDetector()
    parlay_builder = ParlayBuilder(correlation_detector)
    parlay_optimizer = ParlayOptimizer(bankroll=10000, max_parlay_stake=200)
    parlay_validator = ParlayValidator()
    
    # Example projections (would come from probability models)
    projections = [
        ModelProjection(
            market_id="game1_moneyline",
            game_id="game1",
            market_type=MarketType.MONEYLINE,
            model_probability=0.55,
            confidence_level=75,
            edge_percentage=5.2,
            expected_value=0.08,
            kelly_fraction=0.12,
            reasoning="Home team advantage"
        ),
        ModelProjection(
            market_id="game1_total",
            game_id="game1",
            market_type=MarketType.TOTAL,
            model_probability=0.58,
            confidence_level=70,
            edge_percentage=3.8,
            expected_value=0.06,
            kelly_fraction=0.08,
            reasoning="High pace matchup"
        ),
        ModelProjection(
            market_id="game2_spread",
            game_id="game2",
            market_type=MarketType.SPREAD,
            model_probability=0.52,
            confidence_level=65,
            edge_percentage=2.1,
            expected_value=0.03,
            kelly_fraction=0.05,
            reasoning="Line value"
        )
    ]
    
    # Example market odds
    market_odds = [
        MarketOdds(
            market_id="game1_moneyline",
            game_id="game1",
            market_type=MarketType.MONEYLINE,
            bookmaker=Bookmaker.FANDUEL,
            american_odds=-110,
            decimal_odds=1.909,
            implied_probability=0.524
        ),
        MarketOdds(
            market_id="game1_total",
            game_id="game1",
            market_type=MarketType.TOTAL,
            bookmaker=Bookmaker.FANDUEL,
            american_odds=-105,
            decimal_odds=1.952,
            implied_probability=0.512,
            line=225.5
        ),
        MarketOdds(
            market_id="game2_spread",
            game_id="game2",
            market_type=MarketType.SPREAD,
            bookmaker=Bookmaker.FANDUEL,
            american_odds=-110,
            decimal_odds=1.909,
            implied_probability=0.524,
            line=-3.5
        )
    ]
    
    # Build parlay candidates
    candidates = parlay_builder.build_parlay_candidates(projections, market_odds)
    
    print(f"Generated {len(candidates)} parlay candidates")
    
    for i, candidate in enumerate(candidates[:3]):
        print(f"\nCandidate {i+1}:")
        print(f"  Legs: {len(candidate.legs)}")
        print(f"  Combined odds: {candidate.combined_odds:.2f}")
        print(f"  Combined probability: {candidate.combined_probability:.1%}")
        print(f"  Expected value: {candidate.expected_value:+.3f}")
        print(f"  Kelly fraction: {candidate.kelly_fraction:.3f}")
        print(f"  Correlation risk: {candidate.correlation_risk:.2f}")
        print(f"  Confidence: {candidate.confidence_score:.1%}")
        print(f"  Reasoning: {candidate.reasoning}")
    
    # Optimize selection
    optimized_candidates = parlay_optimizer.optimize_parlay_selection(candidates)
    stakes = parlay_optimizer.calculate_optimal_stakes(optimized_candidates)
    
    print(f"\nOptimized to {len(optimized_candidates)} candidates")
    for candidate in optimized_candidates:
        stake = stakes[candidate.parlay_id]
        print(f"  {candidate.parlay_id}: ${stake:.2f} stake")
    
    # Get bookmaker recommendations
    recommendations = parlay_validator.get_bookmaker_recommendations(optimized_candidates)
    print(f"\nBookmaker recommendations:")
    for bookmaker, recs in recommendations.items():
        print(f"  {bookmaker}: {len(recs)} valid parlays")

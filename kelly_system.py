"""
Professional Sports Betting System - Kelly Criterion Staking System
Advanced bankroll management with fractional Kelly, risk controls, and position sizing.
"""

import math
import statistics
from datetime import datetime, timedelta, date
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
import json

from models import (
    BankrollManager, BetTicket, ParlayCandidate, ModelProjection,
    BetType, calculate_kelly_fraction, calculate_expected_value
)


@dataclass
class RiskLimits:
    """Risk management limits and constraints."""
    max_single_bet_percent: float = 0.05  # 5% of bankroll
    max_daily_exposure_percent: float = 0.15  # 15% of bankroll
    max_weekly_exposure_percent: float = 0.30  # 30% of bankroll
    max_parlay_stake_percent: float = 0.03  # 3% of bankroll
    max_correlation_exposure: float = 0.10  # 10% of bankroll in correlated bets
    kelly_fraction_multiplier: float = 0.25  # Fractional Kelly (25% of full Kelly)
    min_bet_size: float = 10.0  # Minimum bet size
    max_bet_size: float = 1000.0  # Maximum bet size
    stop_loss_percent: float = 0.20  # Stop loss at 20% drawdown
    max_consecutive_losses: int = 5  # Stop after 5 consecutive losses


@dataclass
class PositionSizing:
    """Position sizing calculation result."""
    recommended_stake: float
    kelly_fraction: float
    risk_adjusted_stake: float
    max_allowed_stake: float
    confidence_multiplier: float
    correlation_adjustment: float
    reasoning: str
    warnings: List[str] = field(default_factory=list)


@dataclass
class BankrollSnapshot:
    """Snapshot of bankroll state at a point in time."""
    timestamp: datetime
    total_bankroll: float
    available_bankroll: float
    daily_exposure: float
    weekly_exposure: float
    open_positions: int
    total_at_risk: float
    unrealized_pnl: float = 0.0
    realized_pnl: float = 0.0


class KellyCalculator:
    """Advanced Kelly criterion calculator with risk adjustments."""
    
    def __init__(self, risk_limits: RiskLimits = None):
        self.risk_limits = risk_limits or RiskLimits()
        self.bankroll_history = []
        self.bet_history = []
        self.correlation_tracker = {}
    
    def calculate_position_size(self, projection: ModelProjection, 
                              current_bankroll: BankrollManager,
                              correlation_exposure: float = 0.0) -> PositionSizing:
        """Calculate optimal position size using Kelly criterion with risk adjustments."""
        
        warnings = []
        
        # Calculate base Kelly fraction
        kelly_fraction = calculate_kelly_fraction(
            projection.model_probability, 
            projection.expected_value + 1.0  # Convert EV to decimal odds
        )
        
        # Apply fractional Kelly
        fractional_kelly = kelly_fraction * self.risk_limits.kelly_fraction_multiplier
        
        # Calculate base stake
        base_stake = fractional_kelly * current_bankroll.available_bankroll
        
        # Apply confidence multiplier
        confidence_multiplier = self._calculate_confidence_multiplier(projection.confidence_level)
        confidence_adjusted_stake = base_stake * confidence_multiplier
        
        # Apply correlation adjustment
        correlation_adjustment = self._calculate_correlation_adjustment(correlation_exposure)
        correlation_adjusted_stake = confidence_adjusted_stake * correlation_adjustment
        
        # Apply risk limits
        max_single_bet = current_bankroll.available_bankroll * self.risk_limits.max_single_bet_percent
        max_daily_exposure = current_bankroll.available_bankroll * self.risk_limits.max_daily_exposure_percent
        
        # Check daily exposure limit
        if current_bankroll.current_daily_exposure >= max_daily_exposure:
            warnings.append("Daily exposure limit reached")
            recommended_stake = 0.0
        else:
            remaining_daily_capacity = max_daily_exposure - current_bankroll.current_daily_exposure
            recommended_stake = min(correlation_adjusted_stake, remaining_daily_capacity)
        
        # Apply absolute limits
        recommended_stake = max(self.risk_limits.min_bet_size, recommended_stake)
        recommended_stake = min(recommended_stake, max_single_bet)
        recommended_stake = min(recommended_stake, self.risk_limits.max_bet_size)
        
        # Generate reasoning
        reasoning = self._generate_stake_reasoning(
            kelly_fraction, fractional_kelly, confidence_multiplier, 
            correlation_adjustment, recommended_stake
        )
        
        return PositionSizing(
            recommended_stake=recommended_stake,
            kelly_fraction=kelly_fraction,
            risk_adjusted_stake=correlation_adjusted_stake,
            max_allowed_stake=max_single_bet,
            confidence_multiplier=confidence_multiplier,
            correlation_adjustment=correlation_adjustment,
            reasoning=reasoning,
            warnings=warnings
        )
    
    def calculate_parlay_stake(self, parlay: ParlayCandidate, 
                             current_bankroll: BankrollManager) -> PositionSizing:
        """Calculate stake for parlay bets."""
        
        warnings = []
        
        # Calculate base Kelly fraction for parlay
        kelly_fraction = calculate_kelly_fraction(
            parlay.combined_probability,
            parlay.combined_odds
        )
        
        # Apply fractional Kelly
        fractional_kelly = kelly_fraction * self.risk_limits.kelly_fraction_multiplier
        
        # Calculate base stake
        base_stake = fractional_kelly * current_bankroll.available_bankroll
        
        # Apply confidence multiplier
        confidence_multiplier = self._calculate_confidence_multiplier(parlay.confidence_score * 100)
        confidence_adjusted_stake = base_stake * confidence_multiplier
        
        # Apply correlation risk adjustment
        correlation_adjustment = 1.0 - (parlay.correlation_risk * 0.5)
        correlation_adjusted_stake = confidence_adjusted_stake * correlation_adjustment
        
        # Apply parlay-specific limits
        max_parlay_stake = current_bankroll.available_bankroll * self.risk_limits.max_parlay_stake_percent
        max_daily_exposure = current_bankroll.available_bankroll * self.risk_limits.max_daily_exposure_percent
        
        # Check limits
        if current_bankroll.current_daily_exposure >= max_daily_exposure:
            warnings.append("Daily exposure limit reached")
            recommended_stake = 0.0
        else:
            remaining_daily_capacity = max_daily_exposure - current_bankroll.current_daily_exposure
            recommended_stake = min(correlation_adjusted_stake, remaining_daily_capacity)
        
        # Apply absolute limits
        recommended_stake = max(self.risk_limits.min_bet_size, recommended_stake)
        recommended_stake = min(recommended_stake, max_parlay_stake)
        recommended_stake = min(recommended_stake, self.risk_limits.max_bet_size)
        
        # Generate reasoning
        reasoning = self._generate_parlay_stake_reasoning(
            kelly_fraction, fractional_kelly, confidence_multiplier,
            correlation_adjustment, parlay.correlation_risk, recommended_stake
        )
        
        return PositionSizing(
            recommended_stake=recommended_stake,
            kelly_fraction=kelly_fraction,
            risk_adjusted_stake=correlation_adjusted_stake,
            max_allowed_stake=max_parlay_stake,
            confidence_multiplier=confidence_multiplier,
            correlation_adjustment=correlation_adjustment,
            reasoning=reasoning,
            warnings=warnings
        )
    
    def _calculate_confidence_multiplier(self, confidence_level: float) -> float:
        """Calculate stake multiplier based on confidence level."""
        if confidence_level >= 90:
            return 1.2
        elif confidence_level >= 80:
            return 1.1
        elif confidence_level >= 70:
            return 1.0
        elif confidence_level >= 60:
            return 0.9
        else:
            return 0.8
    
    def _calculate_correlation_adjustment(self, correlation_exposure: float) -> float:
        """Calculate adjustment for correlation exposure."""
        if correlation_exposure <= 0.05:  # 5% or less
            return 1.0
        elif correlation_exposure <= 0.10:  # 10% or less
            return 0.8
        elif correlation_exposure <= 0.15:  # 15% or less
            return 0.6
        else:
            return 0.4
    
    def _generate_stake_reasoning(self, kelly_fraction: float, fractional_kelly: float,
                                confidence_multiplier: float, correlation_adjustment: float,
                                final_stake: float) -> str:
        """Generate reasoning for stake calculation."""
        reasoning = f"Kelly fraction: {kelly_fraction:.3f}, "
        reasoning += f"Fractional Kelly: {fractional_kelly:.3f}, "
        reasoning += f"Confidence multiplier: {confidence_multiplier:.2f}, "
        reasoning += f"Correlation adjustment: {correlation_adjustment:.2f}, "
        reasoning += f"Final stake: ${final_stake:.2f}"
        
        return reasoning
    
    def _generate_parlay_stake_reasoning(self, kelly_fraction: float, fractional_kelly: float,
                                       confidence_multiplier: float, correlation_adjustment: float,
                                       correlation_risk: float, final_stake: float) -> str:
        """Generate reasoning for parlay stake calculation."""
        reasoning = f"Parlay Kelly: {kelly_fraction:.3f}, "
        reasoning += f"Fractional: {fractional_kelly:.3f}, "
        reasoning += f"Confidence: {confidence_multiplier:.2f}, "
        reasoning += f"Correlation risk: {correlation_risk:.2f}, "
        reasoning += f"Final stake: ${final_stake:.2f}"
        
        return reasoning


class RiskManager:
    """Advanced risk management system."""
    
    def __init__(self, risk_limits: RiskLimits = None):
        self.risk_limits = risk_limits or RiskLimits()
        self.bankroll_snapshots = []
        self.drawdown_history = []
        self.consecutive_losses = 0
        self.daily_pnl = 0.0
        self.weekly_pnl = 0.0
    
    def check_risk_limits(self, bankroll: BankrollManager, 
                         proposed_stake: float) -> Tuple[bool, List[str]]:
        """Check if proposed stake violates risk limits."""
        violations = []
        
        # Check single bet limit
        max_single_bet = bankroll.available_bankroll * self.risk_limits.max_single_bet_percent
        if proposed_stake > max_single_bet:
            violations.append(f"Stake ${proposed_stake:.2f} exceeds single bet limit ${max_single_bet:.2f}")
        
        # Check daily exposure limit
        max_daily_exposure = bankroll.available_bankroll * self.risk_limits.max_daily_exposure_percent
        if bankroll.current_daily_exposure + proposed_stake > max_daily_exposure:
            violations.append(f"Daily exposure would exceed limit of ${max_daily_exposure:.2f}")
        
        # Check weekly exposure limit
        max_weekly_exposure = bankroll.available_bankroll * self.risk_limits.max_weekly_exposure_percent
        if self._get_weekly_exposure() + proposed_stake > max_weekly_exposure:
            violations.append(f"Weekly exposure would exceed limit of ${max_weekly_exposure:.2f}")
        
        # Check drawdown limit
        current_drawdown = self._calculate_drawdown(bankroll)
        if current_drawdown > self.risk_limits.stop_loss_percent:
            violations.append(f"Drawdown {current_drawdown:.1%} exceeds stop loss limit {self.risk_limits.stop_loss_percent:.1%}")
        
        # Check consecutive losses
        if self.consecutive_losses >= self.risk_limits.max_consecutive_losses:
            violations.append(f"Consecutive losses {self.consecutive_losses} exceeds limit {self.risk_limits.max_consecutive_losses}")
        
        return len(violations) == 0, violations
    
    def update_bet_result(self, bet_ticket: BetTicket, result: str, payout: float = 0.0):
        """Update risk tracking with bet result."""
        if result == "won":
            self.consecutive_losses = 0
            self.daily_pnl += payout - bet_ticket.stake_amount
            self.weekly_pnl += payout - bet_ticket.stake_amount
        elif result == "lost":
            self.consecutive_losses += 1
            self.daily_pnl -= bet_ticket.stake_amount
            self.weekly_pnl -= bet_ticket.stake_amount
        
        # Update drawdown history
        self._update_drawdown_history()
    
    def _get_weekly_exposure(self) -> float:
        """Get current weekly exposure."""
        # This would track weekly exposure from bet history
        # For now, return daily exposure as approximation
        return self.daily_pnl
    
    def _calculate_drawdown(self, bankroll: BankrollManager) -> float:
        """Calculate current drawdown from peak."""
        if not self.bankroll_snapshots:
            return 0.0
        
        peak_bankroll = max(snapshot.total_bankroll for snapshot in self.bankroll_snapshots)
        current_bankroll = bankroll.total_bankroll
        
        if peak_bankroll == 0:
            return 0.0
        
        return (peak_bankroll - current_bankroll) / peak_bankroll
    
    def _update_drawdown_history(self):
        """Update drawdown history."""
        # This would be called periodically to track drawdown over time
        pass
    
    def take_bankroll_snapshot(self, bankroll: BankrollManager):
        """Take a snapshot of current bankroll state."""
        snapshot = BankrollSnapshot(
            timestamp=datetime.now(),
            total_bankroll=bankroll.total_bankroll,
            available_bankroll=bankroll.available_bankroll,
            daily_exposure=bankroll.current_daily_exposure,
            weekly_exposure=self._get_weekly_exposure(),
            open_positions=len([t for t in self._get_open_tickets() if t.status == "pending"]),
            total_at_risk=bankroll.current_daily_exposure
        )
        
        self.bankroll_snapshots.append(snapshot)
        
        # Keep only last 30 days of snapshots
        cutoff_date = datetime.now() - timedelta(days=30)
        self.bankroll_snapshots = [
            s for s in self.bankroll_snapshots 
            if s.timestamp > cutoff_date
        ]
    
    def _get_open_tickets(self) -> List[BetTicket]:
        """Get list of open bet tickets."""
        # This would integrate with the main data manager
        return []
    
    def get_risk_report(self, bankroll: BankrollManager) -> Dict:
        """Generate comprehensive risk report."""
        current_drawdown = self._calculate_drawdown(bankroll)
        
        return {
            'timestamp': datetime.now().isoformat(),
            'bankroll_status': {
                'total_bankroll': bankroll.total_bankroll,
                'available_bankroll': bankroll.available_bankroll,
                'daily_exposure': bankroll.current_daily_exposure,
                'daily_exposure_percent': (bankroll.current_daily_exposure / bankroll.total_bankroll) * 100
            },
            'risk_metrics': {
                'current_drawdown': current_drawdown,
                'consecutive_losses': self.consecutive_losses,
                'daily_pnl': self.daily_pnl,
                'weekly_pnl': self.weekly_pnl
            },
            'limits_status': {
                'daily_exposure_limit': self.risk_limits.max_daily_exposure_percent * 100,
                'single_bet_limit': self.risk_limits.max_single_bet_percent * 100,
                'stop_loss_limit': self.risk_limits.stop_loss_percent * 100,
                'consecutive_loss_limit': self.risk_limits.max_consecutive_losses
            },
            'warnings': self._generate_risk_warnings(bankroll, current_drawdown)
        }
    
    def _generate_risk_warnings(self, bankroll: BankrollManager, drawdown: float) -> List[str]:
        """Generate risk warnings."""
        warnings = []
        
        if drawdown > self.risk_limits.stop_loss_percent * 0.8:
            warnings.append(f"Approaching stop loss limit: {drawdown:.1%}")
        
        if bankroll.current_daily_exposure > bankroll.available_bankroll * self.risk_limits.max_daily_exposure_percent * 0.8:
            warnings.append("Approaching daily exposure limit")
        
        if self.consecutive_losses >= self.risk_limits.max_consecutive_losses - 1:
            warnings.append(f"Approaching consecutive loss limit: {self.consecutive_losses}")
        
        return warnings


class BankrollOptimizer:
    """Optimize bankroll allocation across multiple opportunities."""
    
    def __init__(self, kelly_calculator: KellyCalculator, risk_manager: RiskManager):
        self.kelly_calculator = kelly_calculator
        self.risk_manager = risk_manager
    
    def optimize_portfolio_allocation(self, opportunities: List[ModelProjection],
                                    bankroll: BankrollManager) -> Dict[str, PositionSizing]:
        """Optimize allocation across multiple betting opportunities."""
        
        # Calculate position sizes for all opportunities
        position_sizes = {}
        for opportunity in opportunities:
            sizing = self.kelly_calculator.calculate_position_size(opportunity, bankroll)
            position_sizes[opportunity.market_id] = sizing
        
        # Apply portfolio-level constraints
        total_allocated = sum(sizing.recommended_stake for sizing in position_sizes.values())
        max_total_allocation = bankroll.available_bankroll * 0.20  # Max 20% of bankroll
        
        if total_allocated > max_total_allocation:
            # Scale down all positions proportionally
            scale_factor = max_total_allocation / total_allocated
            for sizing in position_sizes.values():
                sizing.recommended_stake *= scale_factor
        
        return position_sizes
    
    def optimize_parlay_allocation(self, parlay_candidates: List[ParlayCandidate],
                                 bankroll: BankrollManager) -> Dict[str, PositionSizing]:
        """Optimize allocation across parlay candidates."""
        
        position_sizes = {}
        for parlay in parlay_candidates:
            sizing = self.kelly_calculator.calculate_parlay_stake(parlay, bankroll)
            position_sizes[parlay.parlay_id] = sizing
        
        # Apply portfolio constraints
        total_allocated = sum(sizing.recommended_stake for sizing in position_sizes.values())
        max_parlay_allocation = bankroll.available_bankroll * 0.10  # Max 10% in parlays
        
        if total_allocated > max_parlay_allocation:
            scale_factor = max_parlay_allocation / total_allocated
            for sizing in position_sizes.values():
                sizing.recommended_stake *= scale_factor
        
        return position_sizes


class KellyBacktester:
    """Backtest Kelly criterion performance."""
    
    def __init__(self):
        self.backtest_results = []
        self.performance_metrics = {}
    
    def run_backtest(self, historical_bets: List[Dict], 
                    initial_bankroll: float = 10000.0,
                    kelly_multiplier: float = 0.25) -> Dict:
        """Run Kelly criterion backtest on historical data."""
        
        bankroll = initial_bankroll
        peak_bankroll = initial_bankroll
        max_drawdown = 0.0
        bet_count = 0
        win_count = 0
        total_staked = 0.0
        total_won = 0.0
        
        for bet in historical_bets:
            # Calculate Kelly stake
            kelly_fraction = calculate_kelly_fraction(
                bet['model_probability'], 
                bet['decimal_odds']
            )
            
            stake = kelly_fraction * bankroll * kelly_multiplier
            stake = max(10.0, min(stake, bankroll * 0.05))  # Apply limits
            
            # Update bankroll
            bankroll -= stake
            total_staked += stake
            
            # Simulate bet result
            if bet['actual_result']:
                payout = stake * bet['decimal_odds']
                bankroll += payout
                total_won += payout
                win_count += 1
            else:
                payout = 0.0
            
            bet_count += 1
            
            # Track drawdown
            if bankroll > peak_bankroll:
                peak_bankroll = bankroll
            
            current_drawdown = (peak_bankroll - bankroll) / peak_bankroll
            max_drawdown = max(max_drawdown, current_drawdown)
        
        # Calculate performance metrics
        final_bankroll = bankroll
        total_return = (final_bankroll - initial_bankroll) / initial_bankroll
        win_rate = win_count / bet_count if bet_count > 0 else 0
        roi = (total_won - total_staked) / total_staked if total_staked > 0 else 0
        
        return {
            'initial_bankroll': initial_bankroll,
            'final_bankroll': final_bankroll,
            'total_return': total_return,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'roi': roi,
            'total_bets': bet_count,
            'total_staked': total_staked,
            'total_won': total_won,
            'kelly_multiplier': kelly_multiplier
        }


# Example usage
if __name__ == "__main__":
    # Create components
    risk_limits = RiskLimits()
    kelly_calculator = KellyCalculator(risk_limits)
    risk_manager = RiskManager(risk_limits)
    bankroll_optimizer = BankrollOptimizer(kelly_calculator, risk_manager)
    
    # Example bankroll
    bankroll = BankrollManager(
        total_bankroll=10000.0,
        available_bankroll=10000.0,
        max_daily_exposure=1500.0,
        max_single_bet=500.0,
        max_parlay_stake=300.0
    )
    
    # Example projection
    projection = ModelProjection(
        market_id="test_market",
        game_id="test_game",
        market_type=MarketType.MONEYLINE,
        model_probability=0.55,
        confidence_level=75,
        edge_percentage=5.2,
        expected_value=0.08,
        kelly_fraction=0.12,
        reasoning="Home team advantage"
    )
    
    # Calculate position size
    position_sizing = kelly_calculator.calculate_position_size(projection, bankroll)
    
    print(f"Position Sizing Results:")
    print(f"  Recommended stake: ${position_sizing.recommended_stake:.2f}")
    print(f"  Kelly fraction: {position_sizing.kelly_fraction:.3f}")
    print(f"  Confidence multiplier: {position_sizing.confidence_multiplier:.2f}")
    print(f"  Correlation adjustment: {position_sizing.correlation_adjustment:.2f}")
    print(f"  Reasoning: {position_sizing.reasoning}")
    
    if position_sizing.warnings:
        print(f"  Warnings: {', '.join(position_sizing.warnings)}")
    
    # Check risk limits
    is_valid, violations = risk_manager.check_risk_limits(bankroll, position_sizing.recommended_stake)
    print(f"\nRisk Check: {'PASS' if is_valid else 'FAIL'}")
    if violations:
        for violation in violations:
            print(f"  {violation}")
    
    # Generate risk report
    risk_report = risk_manager.get_risk_report(bankroll)
    print(f"\nRisk Report:")
    print(f"  Bankroll: ${risk_report['bankroll_status']['total_bankroll']:.2f}")
    print(f"  Daily exposure: {risk_report['bankroll_status']['daily_exposure_percent']:.1f}%")
    print(f"  Drawdown: {risk_report['risk_metrics']['current_drawdown']:.1%}")
    print(f"  Consecutive losses: {risk_report['risk_metrics']['consecutive_losses']}")
    
    if risk_report['warnings']:
        print(f"  Warnings: {', '.join(risk_report['warnings'])}")

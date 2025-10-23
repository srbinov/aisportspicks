"""
Professional Sports Betting System - Betting Logger & Performance Analytics
Comprehensive bet tracking, performance analysis, and reporting system.
"""

import json
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta, date
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field, asdict
import statistics
import math

from models import (
    BetTicket, ModelProjection, ParlayCandidate, BankrollManager,
    PerformanceMetrics, BetType, MarketType
)


@dataclass
class BetRecord:
    """Detailed bet record for tracking and analysis."""
    ticket_id: str
    bet_type: BetType
    market_type: MarketType
    game_id: str
    team_players: List[str]  # Teams or players involved
    selection: str  # "over", "under", "home", "away", etc.
    stake_amount: float
    odds_american: int
    odds_decimal: float
    implied_probability: float
    model_probability: float
    edge_percentage: float
    expected_value: float
    kelly_fraction: float
    confidence_level: float
    bookmaker: str
    placed_at: datetime
    settled_at: Optional[datetime] = None
    result: Optional[str] = None  # "won", "lost", "cancelled", "void"
    payout: Optional[float] = None
    net_profit: Optional[float] = None
    notes: str = ""
    reasoning: str = ""
    correlation_risk: float = 0.0
    line_movement: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PerformanceAnalysis:
    """Performance analysis results."""
    period_start: datetime
    period_end: datetime
    total_bets: int
    winning_bets: int
    losing_bets: int
    cancelled_bets: int
    win_rate: float
    total_staked: float
    total_won: float
    total_lost: float
    net_profit: float
    roi_percentage: float
    average_bet_size: float
    average_odds: float
    average_edge: float
    average_confidence: float
    sharpe_ratio: float
    max_drawdown: float
    max_winning_streak: int
    max_losing_streak: int
    profit_factor: float
    kelly_performance: float
    by_market_type: Dict[str, Dict] = field(default_factory=dict)
    by_bet_type: Dict[str, Dict] = field(default_factory=dict)
    by_bookmaker: Dict[str, Dict] = field(default_factory=dict)
    daily_performance: List[Dict] = field(default_factory=list)
    monthly_performance: List[Dict] = field(default_factory=list)


class BettingLogger:
    """Comprehensive betting logger and database manager."""
    
    def __init__(self, db_path: str = "betting_log.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database for bet tracking."""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create bets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bets (
                ticket_id TEXT PRIMARY KEY,
                bet_type TEXT NOT NULL,
                market_type TEXT NOT NULL,
                game_id TEXT NOT NULL,
                team_players TEXT NOT NULL,
                selection TEXT NOT NULL,
                stake_amount REAL NOT NULL,
                odds_american INTEGER NOT NULL,
                odds_decimal REAL NOT NULL,
                implied_probability REAL NOT NULL,
                model_probability REAL NOT NULL,
                edge_percentage REAL NOT NULL,
                expected_value REAL NOT NULL,
                kelly_fraction REAL NOT NULL,
                confidence_level REAL NOT NULL,
                bookmaker TEXT NOT NULL,
                placed_at TIMESTAMP NOT NULL,
                settled_at TIMESTAMP,
                result TEXT,
                payout REAL,
                net_profit REAL,
                notes TEXT,
                reasoning TEXT,
                correlation_risk REAL DEFAULT 0.0,
                line_movement TEXT
            )
        ''')
        
        # Create performance snapshots table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance_snapshots (
                snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,
                snapshot_date DATE NOT NULL,
                total_bankroll REAL NOT NULL,
                available_bankroll REAL NOT NULL,
                daily_pnl REAL NOT NULL,
                weekly_pnl REAL NOT NULL,
                monthly_pnl REAL NOT NULL,
                total_bets INTEGER NOT NULL,
                winning_bets INTEGER NOT NULL,
                win_rate REAL NOT NULL,
                roi_percentage REAL NOT NULL,
                max_drawdown REAL NOT NULL,
                sharpe_ratio REAL NOT NULL,
                snapshot_data TEXT
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bets_placed_at ON bets(placed_at)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bets_result ON bets(result)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bets_market_type ON bets(market_type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bets_bookmaker ON bets(bookmaker)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_snapshots_date ON performance_snapshots(snapshot_date)')
        
        conn.commit()
        conn.close()
    
    def log_bet(self, bet_record: BetRecord):
        """Log a bet to the database."""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO bets (
                ticket_id, bet_type, market_type, game_id, team_players,
                selection, stake_amount, odds_american, odds_decimal,
                implied_probability, model_probability, edge_percentage,
                expected_value, kelly_fraction, confidence_level, bookmaker,
                placed_at, settled_at, result, payout, net_profit,
                notes, reasoning, correlation_risk, line_movement
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            bet_record.ticket_id,
            bet_record.bet_type.value,
            bet_record.market_type.value,
            bet_record.game_id,
            json.dumps(bet_record.team_players),
            bet_record.selection,
            bet_record.stake_amount,
            bet_record.odds_american,
            bet_record.odds_decimal,
            bet_record.implied_probability,
            bet_record.model_probability,
            bet_record.edge_percentage,
            bet_record.expected_value,
            bet_record.kelly_fraction,
            bet_record.confidence_level,
            bet_record.bookmaker,
            bet_record.placed_at.isoformat(),
            bet_record.settled_at.isoformat() if bet_record.settled_at else None,
            bet_record.result,
            bet_record.payout,
            bet_record.net_profit,
            bet_record.notes,
            bet_record.reasoning,
            bet_record.correlation_risk,
            json.dumps(bet_record.line_movement)
        ))
        
        conn.commit()
        conn.close()
    
    def update_bet_result(self, ticket_id: str, result: str, payout: float = None, notes: str = ""):
        """Update bet result and payout."""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get current bet record
        cursor.execute('SELECT stake_amount FROM bets WHERE ticket_id = ?', (ticket_id,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            raise ValueError(f"Bet {ticket_id} not found")
        
        stake_amount = row[0]
        net_profit = None
        
        if result == "won" and payout:
            net_profit = payout - stake_amount
        elif result == "lost":
            net_profit = -stake_amount
        elif result in ["cancelled", "void"]:
            net_profit = 0.0
        
        # Update bet record
        cursor.execute('''
            UPDATE bets 
            SET settled_at = ?, result = ?, payout = ?, net_profit = ?, notes = ?
            WHERE ticket_id = ?
        ''', (
            datetime.now().isoformat(),
            result,
            payout,
            net_profit,
            notes,
            ticket_id
        ))
        
        conn.commit()
        conn.close()
    
    def get_bet_history(self, start_date: datetime = None, end_date: datetime = None,
                       market_type: MarketType = None, bet_type: BetType = None) -> List[BetRecord]:
        """Get bet history with optional filters."""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = 'SELECT * FROM bets WHERE 1=1'
        params = []
        
        if start_date:
            query += ' AND placed_at >= ?'
            params.append(start_date.isoformat())
        
        if end_date:
            query += ' AND placed_at <= ?'
            params.append(end_date.isoformat())
        
        if market_type:
            query += ' AND market_type = ?'
            params.append(market_type.value)
        
        if bet_type:
            query += ' AND bet_type = ?'
            params.append(bet_type.value)
        
        query += ' ORDER BY placed_at DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        # Convert to BetRecord objects
        bets = []
        for row in rows:
            bet = BetRecord(
                ticket_id=row[0],
                bet_type=BetType(row[1]),
                market_type=MarketType(row[2]),
                game_id=row[3],
                team_players=json.loads(row[4]),
                selection=row[5],
                stake_amount=row[6],
                odds_american=row[7],
                odds_decimal=row[8],
                implied_probability=row[9],
                model_probability=row[10],
                edge_percentage=row[11],
                expected_value=row[12],
                kelly_fraction=row[13],
                confidence_level=row[14],
                bookmaker=row[15],
                placed_at=datetime.fromisoformat(row[16]),
                settled_at=datetime.fromisoformat(row[17]) if row[17] else None,
                result=row[18],
                payout=row[19],
                net_profit=row[20],
                notes=row[21] or "",
                reasoning=row[22] or "",
                correlation_risk=row[23] or 0.0,
                line_movement=json.loads(row[24]) if row[24] else {}
            )
            bets.append(bet)
        
        conn.close()
        return bets
    
    def take_performance_snapshot(self, bankroll: BankrollManager, performance: PerformanceMetrics):
        """Take a daily performance snapshot."""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get recent bet data for calculations
        recent_bets = self.get_bet_history(
            start_date=datetime.now() - timedelta(days=1)
        )
        
        daily_pnl = sum(bet.net_profit for bet in recent_bets if bet.net_profit is not None)
        
        cursor.execute('''
            INSERT INTO performance_snapshots (
                snapshot_date, total_bankroll, available_bankroll,
                daily_pnl, weekly_pnl, monthly_pnl, total_bets,
                winning_bets, win_rate, roi_percentage, max_drawdown,
                sharpe_ratio, snapshot_data
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            date.today().isoformat(),
            bankroll.total_bankroll,
            bankroll.available_bankroll,
            daily_pnl,
            performance.total_won - performance.total_staked,
            performance.roi_percentage,
            performance.total_bets,
            performance.winning_bets,
            performance.hit_rate,
            performance.roi_percentage,
            performance.max_drawdown,
            performance.sharpe_ratio,
            json.dumps(asdict(performance))
        ))
        
        conn.commit()
        conn.close()


class PerformanceAnalyzer:
    """Advanced performance analysis and reporting."""
    
    def __init__(self, logger: BettingLogger):
        self.logger = logger
    
    def analyze_performance(self, start_date: datetime, end_date: datetime) -> PerformanceAnalysis:
        """Comprehensive performance analysis for a period."""
        
        bets = self.logger.get_bet_history(start_date, end_date)
        
        if not bets:
            return self._empty_analysis(start_date, end_date)
        
        # Basic metrics
        total_bets = len(bets)
        winning_bets = len([b for b in bets if b.result == "won"])
        losing_bets = len([b for b in bets if b.result == "lost"])
        cancelled_bets = len([b for b in bets if b.result in ["cancelled", "void"]])
        
        win_rate = winning_bets / total_bets if total_bets > 0 else 0
        
        # Financial metrics
        total_staked = sum(b.stake_amount for b in bets)
        total_won = sum(b.payout for b in bets if b.result == "won" and b.payout)
        total_lost = sum(b.stake_amount for b in bets if b.result == "lost")
        net_profit = total_won - total_staked
        
        roi_percentage = (net_profit / total_staked * 100) if total_staked > 0 else 0
        
        # Statistical metrics
        average_bet_size = total_staked / total_bets if total_bets > 0 else 0
        average_odds = statistics.mean([b.odds_decimal for b in bets])
        average_edge = statistics.mean([b.edge_percentage for b in bets])
        average_confidence = statistics.mean([b.confidence_level for b in bets])
        
        # Risk metrics
        sharpe_ratio = self._calculate_sharpe_ratio(bets)
        max_drawdown = self._calculate_max_drawdown(bets)
        
        # Streak analysis
        max_winning_streak, max_losing_streak = self._calculate_streaks(bets)
        
        # Profit factor
        profit_factor = total_won / total_lost if total_lost > 0 else float('inf')
        
        # Kelly performance
        kelly_performance = self._calculate_kelly_performance(bets)
        
        # Detailed breakdowns
        by_market_type = self._analyze_by_market_type(bets)
        by_bet_type = self._analyze_by_bet_type(bets)
        by_bookmaker = self._analyze_by_bookmaker(bets)
        
        # Time series analysis
        daily_performance = self._analyze_daily_performance(bets, start_date, end_date)
        monthly_performance = self._analyze_monthly_performance(bets, start_date, end_date)
        
        return PerformanceAnalysis(
            period_start=start_date,
            period_end=end_date,
            total_bets=total_bets,
            winning_bets=winning_bets,
            losing_bets=losing_bets,
            cancelled_bets=cancelled_bets,
            win_rate=win_rate,
            total_staked=total_staked,
            total_won=total_won,
            total_lost=total_lost,
            net_profit=net_profit,
            roi_percentage=roi_percentage,
            average_bet_size=average_bet_size,
            average_odds=average_odds,
            average_edge=average_edge,
            average_confidence=average_confidence,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_drawdown,
            max_winning_streak=max_winning_streak,
            max_losing_streak=max_losing_streak,
            profit_factor=profit_factor,
            kelly_performance=kelly_performance,
            by_market_type=by_market_type,
            by_bet_type=by_bet_type,
            by_bookmaker=by_bookmaker,
            daily_performance=daily_performance,
            monthly_performance=monthly_performance
        )
    
    def _empty_analysis(self, start_date: datetime, end_date: datetime) -> PerformanceAnalysis:
        """Return empty analysis for periods with no bets."""
        return PerformanceAnalysis(
            period_start=start_date,
            period_end=end_date,
            total_bets=0,
            winning_bets=0,
            losing_bets=0,
            cancelled_bets=0,
            win_rate=0.0,
            total_staked=0.0,
            total_won=0.0,
            total_lost=0.0,
            net_profit=0.0,
            roi_percentage=0.0,
            average_bet_size=0.0,
            average_odds=0.0,
            average_edge=0.0,
            average_confidence=0.0,
            sharpe_ratio=0.0,
            max_drawdown=0.0,
            max_winning_streak=0,
            max_losing_streak=0,
            profit_factor=0.0,
            kelly_performance=0.0
        )
    
    def _calculate_sharpe_ratio(self, bets: List[BetRecord]) -> float:
        """Calculate Sharpe ratio for bet returns."""
        returns = [b.net_profit / b.stake_amount for b in bets if b.net_profit is not None and b.stake_amount > 0]
        
        if len(returns) < 2:
            return 0.0
        
        mean_return = statistics.mean(returns)
        std_return = statistics.stdev(returns)
        
        return mean_return / std_return if std_return > 0 else 0.0
    
    def _calculate_max_drawdown(self, bets: List[BetRecord]) -> float:
        """Calculate maximum drawdown."""
        cumulative_pnl = 0
        peak = 0
        max_drawdown = 0
        
        for bet in sorted(bets, key=lambda x: x.placed_at):
            if bet.net_profit is not None:
                cumulative_pnl += bet.net_profit
                peak = max(peak, cumulative_pnl)
                drawdown = peak - cumulative_pnl
                max_drawdown = max(max_drawdown, drawdown)
        
        return max_drawdown
    
    def _calculate_streaks(self, bets: List[BetRecord]) -> Tuple[int, int]:
        """Calculate maximum winning and losing streaks."""
        sorted_bets = sorted(bets, key=lambda x: x.placed_at)
        
        current_win_streak = 0
        current_loss_streak = 0
        max_win_streak = 0
        max_loss_streak = 0
        
        for bet in sorted_bets:
            if bet.result == "won":
                current_win_streak += 1
                current_loss_streak = 0
                max_win_streak = max(max_win_streak, current_win_streak)
            elif bet.result == "lost":
                current_loss_streak += 1
                current_win_streak = 0
                max_loss_streak = max(max_loss_streak, current_loss_streak)
            else:
                # Cancelled or void - reset streaks
                current_win_streak = 0
                current_loss_streak = 0
        
        return max_win_streak, max_loss_streak
    
    def _calculate_kelly_performance(self, bets: List[BetRecord]) -> float:
        """Calculate Kelly criterion performance."""
        kelly_bets = [b for b in bets if b.kelly_fraction > 0 and b.net_profit is not None]
        
        if not kelly_bets:
            return 0.0
        
        # Calculate actual vs expected returns
        actual_returns = [b.net_profit / b.stake_amount for b in kelly_bets]
        expected_returns = [b.expected_value for b in kelly_bets]
        
        actual_avg = statistics.mean(actual_returns)
        expected_avg = statistics.mean(expected_returns)
        
        return actual_avg - expected_avg
    
    def _analyze_by_market_type(self, bets: List[BetRecord]) -> Dict[str, Dict]:
        """Analyze performance by market type."""
        analysis = {}
        
        for market_type in MarketType:
            market_bets = [b for b in bets if b.market_type == market_type]
            
            if not market_bets:
                continue
            
            total_bets = len(market_bets)
            winning_bets = len([b for b in market_bets if b.result == "won"])
            total_staked = sum(b.stake_amount for b in market_bets)
            net_profit = sum(b.net_profit for b in market_bets if b.net_profit is not None)
            
            analysis[market_type.value] = {
                "total_bets": total_bets,
                "win_rate": winning_bets / total_bets if total_bets > 0 else 0,
                "total_staked": total_staked,
                "net_profit": net_profit,
                "roi": (net_profit / total_staked * 100) if total_staked > 0 else 0,
                "average_edge": statistics.mean([b.edge_percentage for b in market_bets])
            }
        
        return analysis
    
    def _analyze_by_bet_type(self, bets: List[BetRecord]) -> Dict[str, Dict]:
        """Analyze performance by bet type."""
        analysis = {}
        
        for bet_type in BetType:
            type_bets = [b for b in bets if b.bet_type == bet_type]
            
            if not type_bets:
                continue
            
            total_bets = len(type_bets)
            winning_bets = len([b for b in type_bets if b.result == "won"])
            total_staked = sum(b.stake_amount for b in type_bets)
            net_profit = sum(b.net_profit for b in type_bets if b.net_profit is not None)
            
            analysis[bet_type.value] = {
                "total_bets": total_bets,
                "win_rate": winning_bets / total_bets if total_bets > 0 else 0,
                "total_staked": total_staked,
                "net_profit": net_profit,
                "roi": (net_profit / total_staked * 100) if total_staked > 0 else 0
            }
        
        return analysis
    
    def _analyze_by_bookmaker(self, bets: List[BetRecord]) -> Dict[str, Dict]:
        """Analyze performance by bookmaker."""
        analysis = {}
        
        bookmakers = set(b.bookmaker for b in bets)
        
        for bookmaker in bookmakers:
            bookmaker_bets = [b for b in bets if b.bookmaker == bookmaker]
            
            total_bets = len(bookmaker_bets)
            winning_bets = len([b for b in bookmaker_bets if b.result == "won"])
            total_staked = sum(b.stake_amount for b in bookmaker_bets)
            net_profit = sum(b.net_profit for b in bookmaker_bets if b.net_profit is not None)
            
            analysis[bookmaker] = {
                "total_bets": total_bets,
                "win_rate": winning_bets / total_bets if total_bets > 0 else 0,
                "total_staked": total_staked,
                "net_profit": net_profit,
                "roi": (net_profit / total_staked * 100) if total_staked > 0 else 0,
                "average_odds": statistics.mean([b.odds_decimal for b in bookmaker_bets])
            }
        
        return analysis
    
    def _analyze_daily_performance(self, bets: List[BetRecord], 
                                 start_date: datetime, end_date: datetime) -> List[Dict]:
        """Analyze daily performance."""
        daily_data = {}
        
        for bet in bets:
            date_key = bet.placed_at.date()
            if date_key not in daily_data:
                daily_data[date_key] = {
                    "date": date_key,
                    "bets": 0,
                    "staked": 0.0,
                    "profit": 0.0,
                    "win_rate": 0.0
                }
            
            daily_data[date_key]["bets"] += 1
            daily_data[date_key]["staked"] += bet.stake_amount
            
            if bet.net_profit is not None:
                daily_data[date_key]["profit"] += bet.net_profit
        
        # Calculate win rates
        for date_key, data in daily_data.items():
            date_bets = [b for b in bets if b.placed_at.date() == date_key]
            winning_bets = len([b for b in date_bets if b.result == "won"])
            data["win_rate"] = winning_bets / len(date_bets) if date_bets else 0
        
        return list(daily_data.values())
    
    def _analyze_monthly_performance(self, bets: List[BetRecord], 
                                   start_date: datetime, end_date: datetime) -> List[Dict]:
        """Analyze monthly performance."""
        monthly_data = {}
        
        for bet in bets:
            month_key = bet.placed_at.strftime("%Y-%m")
            if month_key not in monthly_data:
                monthly_data[month_key] = {
                    "month": month_key,
                    "bets": 0,
                    "staked": 0.0,
                    "profit": 0.0,
                    "win_rate": 0.0
                }
            
            monthly_data[month_key]["bets"] += 1
            monthly_data[month_key]["staked"] += bet.stake_amount
            
            if bet.net_profit is not None:
                monthly_data[month_key]["profit"] += bet.net_profit
        
        # Calculate win rates
        for month_key, data in monthly_data.items():
            month_bets = [b for b in bets if b.placed_at.strftime("%Y-%m") == month_key]
            winning_bets = len([b for b in month_bets if b.result == "won"])
            data["win_rate"] = winning_bets / len(month_bets) if month_bets else 0
        
        return list(monthly_data.values())


class ReportGenerator:
    """Generate comprehensive performance reports."""
    
    def __init__(self, analyzer: PerformanceAnalyzer):
        self.analyzer = analyzer
    
    def generate_performance_report(self, analysis: PerformanceAnalysis) -> str:
        """Generate comprehensive performance report."""
        
        report = []
        report.append("=" * 80)
        report.append("BETTING PERFORMANCE REPORT")
        report.append("=" * 80)
        report.append(f"Period: {analysis.period_start.strftime('%Y-%m-%d')} to {analysis.period_end.strftime('%Y-%m-%d')}")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Summary metrics
        report.append("SUMMARY METRICS")
        report.append("-" * 40)
        report.append(f"Total Bets: {analysis.total_bets}")
        report.append(f"Win Rate: {analysis.win_rate:.1%}")
        report.append(f"Total Staked: ${analysis.total_staked:,.2f}")
        report.append(f"Net Profit: ${analysis.net_profit:,.2f}")
        report.append(f"ROI: {analysis.roi_percentage:+.2f}%")
        report.append(f"Average Bet Size: ${analysis.average_bet_size:.2f}")
        report.append(f"Average Edge: {analysis.average_edge:+.2f}%")
        report.append(f"Average Confidence: {analysis.average_confidence:.1f}%")
        report.append("")
        
        # Risk metrics
        report.append("RISK METRICS")
        report.append("-" * 40)
        report.append(f"Sharpe Ratio: {analysis.sharpe_ratio:.2f}")
        report.append(f"Max Drawdown: ${analysis.max_drawdown:,.2f}")
        report.append(f"Max Winning Streak: {analysis.max_winning_streak}")
        report.append(f"Max Losing Streak: {analysis.max_losing_streak}")
        report.append(f"Profit Factor: {analysis.profit_factor:.2f}")
        report.append(f"Kelly Performance: {analysis.kelly_performance:+.3f}")
        report.append("")
        
        # Market type breakdown
        if analysis.by_market_type:
            report.append("PERFORMANCE BY MARKET TYPE")
            report.append("-" * 40)
            for market_type, data in analysis.by_market_type.items():
                report.append(f"{market_type}:")
                report.append(f"  Bets: {data['total_bets']}, Win Rate: {data['win_rate']:.1%}")
                report.append(f"  Staked: ${data['total_staked']:,.2f}, Profit: ${data['net_profit']:,.2f}")
                report.append(f"  ROI: {data['roi']:+.2f}%, Avg Edge: {data['average_edge']:+.2f}%")
                report.append("")
        
        # Bet type breakdown
        if analysis.by_bet_type:
            report.append("PERFORMANCE BY BET TYPE")
            report.append("-" * 40)
            for bet_type, data in analysis.by_bet_type.items():
                report.append(f"{bet_type}:")
                report.append(f"  Bets: {data['total_bets']}, Win Rate: {data['win_rate']:.1%}")
                report.append(f"  Staked: ${data['total_staked']:,.2f}, Profit: ${data['net_profit']:,.2f}")
                report.append(f"  ROI: {data['roi']:+.2f}%")
                report.append("")
        
        # Bookmaker breakdown
        if analysis.by_bookmaker:
            report.append("PERFORMANCE BY BOOKMAKER")
            report.append("-" * 40)
            for bookmaker, data in analysis.by_bookmaker.items():
                report.append(f"{bookmaker}:")
                report.append(f"  Bets: {data['total_bets']}, Win Rate: {data['win_rate']:.1%}")
                report.append(f"  Staked: ${data['total_staked']:,.2f}, Profit: ${data['net_profit']:,.2f}")
                report.append(f"  ROI: {data['roi']:+.2f}%, Avg Odds: {data['average_odds']:.2f}")
                report.append("")
        
        return "\n".join(report)
    
    def generate_csv_report(self, analysis: PerformanceAnalysis, filename: str = None):
        """Generate CSV report for data analysis."""
        
        if not filename:
            filename = f"betting_report_{analysis.period_start.strftime('%Y%m%d')}_{analysis.period_end.strftime('%Y%m%d')}.csv"
        
        # Create DataFrame with summary data
        data = {
            'Metric': [
                'Total Bets', 'Win Rate', 'Total Staked', 'Net Profit', 'ROI',
                'Average Bet Size', 'Average Edge', 'Average Confidence',
                'Sharpe Ratio', 'Max Drawdown', 'Max Winning Streak', 'Max Losing Streak',
                'Profit Factor', 'Kelly Performance'
            ],
            'Value': [
                analysis.total_bets, f"{analysis.win_rate:.1%}", f"${analysis.total_staked:,.2f}",
                f"${analysis.net_profit:,.2f}", f"{analysis.roi_percentage:+.2f}%",
                f"${analysis.average_bet_size:.2f}", f"{analysis.average_edge:+.2f}%",
                f"{analysis.average_confidence:.1f}%", f"{analysis.sharpe_ratio:.2f}",
                f"${analysis.max_drawdown:,.2f}", analysis.max_winning_streak,
                analysis.max_losing_streak, f"{analysis.profit_factor:.2f}",
                f"{analysis.kelly_performance:+.3f}"
            ]
        }
        
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        
        return filename


# Example usage
if __name__ == "__main__":
    # Create components
    logger = BettingLogger()
    analyzer = PerformanceAnalyzer(logger)
    report_generator = ReportGenerator(analyzer)
    
    # Example bet record
    bet_record = BetRecord(
        ticket_id="BET_001",
        bet_type=BetType.SINGLE,
        market_type=MarketType.MONEYLINE,
        game_id="game1",
        team_players=["Golden State Warriors"],
        selection="home",
        stake_amount=100.0,
        odds_american=-110,
        odds_decimal=1.909,
        implied_probability=0.524,
        model_probability=0.55,
        edge_percentage=5.2,
        expected_value=0.08,
        kelly_fraction=0.12,
        confidence_level=75.0,
        bookmaker="Fanduel",
        placed_at=datetime.now() - timedelta(hours=2),
        reasoning="Home team advantage with strong edge"
    )
    
    # Log the bet
    logger.log_bet(bet_record)
    
    # Update bet result (example: won)
    logger.update_bet_result("BET_001", "won", 190.9, "Home team won by 8 points")
    
    # Analyze performance
    start_date = datetime.now() - timedelta(days=30)
    end_date = datetime.now()
    
    analysis = analyzer.analyze_performance(start_date, end_date)
    
    # Generate report
    report = report_generator.generate_performance_report(analysis)
    print(report)
    
    # Generate CSV report
    csv_file = report_generator.generate_csv_report(analysis)
    print(f"\nCSV report saved to: {csv_file}")

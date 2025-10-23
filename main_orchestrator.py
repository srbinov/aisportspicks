"""
Professional Sports Betting System - Main Orchestrator
Complete betting workflow orchestration following the Vegas professional process.
"""

import time
import schedule
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging
import signal
import sys

# Import all system components
from models import DataManager, BankrollManager, PerformanceMetrics
from odds_aggregator import OddsAggregator, LineMovementTracker
from probability_models import ProbabilityCalculator, EdgeDetector, ModelEnsemble
from parlay_engine import ParlayBuilder, ParlayOptimizer, ParlayValidator
from kelly_system import KellyCalculator, RiskManager, BankrollOptimizer
from injury_tracker import InjuryMonitor, LineupAnalyzer, InjuryAlertSystem
from watchlist_system import WatchlistManager, WatchlistCriteria
from betting_logger import BettingLogger, PerformanceAnalyzer, ReportGenerator
from config_system import ConfigManager, EnvironmentConfig


class BettingSystemOrchestrator:
    """Main orchestrator for the professional sports betting system."""
    
    def __init__(self, config_file: str = "betting_config.json"):
        # Initialize configuration
        self.config_manager = ConfigManager(config_file)
        self.env_config = EnvironmentConfig(self.config_manager)
        self.env_config.load_environment_config()
        
        # Setup logging
        self._setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Initialize core components
        self.data_manager = DataManager()
        self.odds_aggregator = OddsAggregator()
        self.line_movement_tracker = LineMovementTracker()
        
        # Initialize models
        self.probability_calculator = ProbabilityCalculator()
        self.edge_detector = EdgeDetector(self.probability_calculator)
        self.model_ensemble = ModelEnsemble()
        
        # Initialize parlay system
        self.parlay_builder = ParlayBuilder(self.odds_aggregator.correlation_detector)
        self.parlay_optimizer = ParlayOptimizer(
            self.config_manager.get_config("bankroll").initial_bankroll,
            self.config_manager.get_config("bankroll").max_parlay_stake_percent * 
            self.config_manager.get_config("bankroll").initial_bankroll
        )
        self.parlay_validator = ParlayValidator()
        
        # Initialize Kelly and risk management
        self.kelly_calculator = KellyCalculator()
        self.risk_manager = RiskManager()
        self.bankroll_optimizer = BankrollOptimizer(self.kelly_calculator, self.risk_manager)
        
        # Initialize monitoring systems
        self.injury_monitor = InjuryMonitor()
        self.lineup_analyzer = LineupAnalyzer()
        self.injury_alert_system = InjuryAlertSystem()
        
        # Initialize watchlist
        watchlist_criteria = WatchlistCriteria(
            min_edge_percentage=self.config_manager.get_config("watchlist").min_edge_percentage,
            min_confidence_level=self.config_manager.get_config("watchlist").min_confidence_level,
            min_expected_value=self.config_manager.get_config("watchlist").min_expected_value
        )
        self.watchlist_manager = WatchlistManager(watchlist_criteria)
        
        # Initialize logging and analytics
        self.betting_logger = BettingLogger()
        self.performance_analyzer = PerformanceAnalyzer(self.betting_logger)
        self.report_generator = ReportGenerator(self.performance_analyzer)
        
        # System state
        self.running = False
        self.last_update = {}
        self.current_games = []
        self.active_bets = []
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        self.logger.info("Betting system orchestrator initialized")
    
    def _setup_logging(self):
        """Setup logging configuration."""
        log_config = self.config_manager.get_config("system")
        
        logging.basicConfig(
            level=getattr(logging, log_config.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_config.log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.stop()
    
    def start(self):
        """Start the betting system."""
        self.logger.info("Starting professional sports betting system...")
        self.running = True
        
        # Load existing data
        self.data_manager.load_from_file("betting_data.json")
        
        # Setup scheduled tasks
        self._setup_scheduled_tasks()
        
        # Start main workflow
        self._run_main_workflow()
    
    def stop(self):
        """Stop the betting system."""
        self.logger.info("Stopping betting system...")
        self.running = False
        
        # Save data
        self.data_manager.save_to_file("betting_data.json")
        
        # Generate final report
        self._generate_daily_report()
        
        self.logger.info("Betting system stopped")
    
    def _setup_scheduled_tasks(self):
        """Setup scheduled tasks for automated operations."""
        
        # Data updates
        schedule.every(5).minutes.do(self._update_odds_data)
        schedule.every(10).minutes.do(self._update_injury_data)
        schedule.every(15).minutes.do(self._update_lineup_data)
        schedule.every(1).hours.do(self._update_team_ratings)
        
        # Model updates
        schedule.every(30).minutes.do(self._update_model_projections)
        schedule.every(1).hours.do(self._update_watchlist)
        
        # Risk management
        schedule.every(15).minutes.do(self._check_risk_limits)
        schedule.every(1).hours.do(self._take_bankroll_snapshot)
        
        # Reporting
        schedule.every().day.at("23:59").do(self._generate_daily_report)
        schedule.every().monday.at("09:00").do(self._generate_weekly_report)
        
        # Maintenance
        schedule.every().day.at("02:00").do(self._cleanup_old_data)
        schedule.every().day.at("03:00").do(self._backup_data)
    
    def _run_main_workflow(self):
        """Run the main betting workflow."""
        self.logger.info("Starting main betting workflow...")
        
        while self.running:
            try:
                # Run scheduled tasks
                schedule.run_pending()
                
                # Main workflow steps
                self._step_1_update_models_and_data()
                self._step_2_flag_high_priority_matchups()
                self._step_3_check_injuries_and_lineups()
                self._step_4_midday_line_shopping()
                self._step_5_late_pregame_checks()
                self._step_6_place_bets()
                self._step_7_live_monitoring()
                
                # Sleep for 1 minute before next iteration
                time.sleep(60)
                
            except Exception as e:
                self.logger.error(f"Error in main workflow: {e}")
                time.sleep(60)  # Continue running even if there's an error
    
    def _step_1_update_models_and_data(self):
        """Step 1: Run/update models & data pulls."""
        self.logger.info("Step 1: Updating models and data...")
        
        # Update team ratings and player usage
        self._update_team_ratings()
        self._update_player_usage()
        
        # Update injury-adjusted lines
        self._update_injury_adjustments()
        
        # Update situational filters
        self._update_situational_filters()
        
        # Pull latest market odds
        self._update_odds_data()
        
        # Update model projections
        self._update_model_projections()
        
        self.logger.info("Step 1 completed: Models and data updated")
    
    def _step_2_flag_high_priority_matchups(self):
        """Step 2: Flag high-priority matchups."""
        self.logger.info("Step 2: Flagging high-priority matchups...")
        
        # Get current games
        self.current_games = self._get_current_games()
        
        # Analyze each game for edges
        high_priority_games = []
        
        for game in self.current_games:
            # Get team ratings
            home_rating = self.data_manager.get_team_rating(game['home_team_id'])
            away_rating = self.data_manager.get_team_rating(game['away_team_id'])
            
            if not home_rating or not away_rating:
                continue
            
            # Calculate model probabilities
            projections = self._calculate_game_projections(game, home_rating, away_rating)
            
            # Check for high-priority opportunities
            high_priority_projs = [
                p for p in projections 
                if abs(p.edge_percentage) >= self.config_manager.get_config("watchlist").min_edge_percentage
                and p.confidence_level >= self.config_manager.get_config("watchlist").min_confidence_level
            ]
            
            if high_priority_projs:
                high_priority_games.append({
                    'game': game,
                    'projections': high_priority_projs
                })
        
        # Update watchlist
        self._update_watchlist_with_games(high_priority_games)
        
        self.logger.info(f"Step 2 completed: {len(high_priority_games)} high-priority games flagged")
    
    def _step_3_check_injuries_and_lineups(self):
        """Step 3: Check injury & lineup news."""
        self.logger.info("Step 3: Checking injuries and lineups...")
        
        # Update injury reports
        self._update_injury_data()
        
        # Check for significant injuries
        high_impact_injuries = self.injury_monitor.get_high_impact_injuries()
        
        for injury_impact in high_impact_injuries:
            # Adjust model projections based on injuries
            self._adjust_projections_for_injury(injury_impact)
            
            # Send alerts
            self.injury_alert_system.check_for_alerts(injury_impact)
        
        # Update lineup information
        self._update_lineup_data()
        
        self.logger.info(f"Step 3 completed: {len(high_impact_injuries)} high-impact injuries processed")
    
    def _step_4_midday_line_shopping(self):
        """Step 4: Midday line shopping and parlay building."""
        self.logger.info("Step 4: Midday line shopping and parlay building...")
        
        # Get current time
        current_time = datetime.now()
        
        # Only run during midday hours (1-3 hours before games)
        if not self._is_midday_period():
            return
        
        # Line shopping for all watchlist items
        watchlist_items = self.watchlist_manager.get_high_priority_items(20)
        
        for item in watchlist_items:
            # Find best odds across books
            best_odds = self.odds_aggregator.get_best_odds(
                item.market_id, 
                item.projection.market_type
            )
            
            if best_odds:
                # Update item with best odds
                item.projection.expected_value = self._calculate_expected_value(
                    item.projection.model_probability, 
                    best_odds.decimal_odds
                )
        
        # Build parlay candidates
        parlay_candidates = self._build_parlay_candidates()
        
        # Optimize parlay selection
        optimized_parlays = self.parlay_optimizer.optimize_parlay_selection(parlay_candidates)
        
        # Add to watchlist
        for parlay in optimized_parlays:
            self.watchlist_manager.add_parlay(parlay, parlay.legs[0].game_info)
        
        self.logger.info(f"Step 4 completed: {len(optimized_parlays)} parlay candidates created")
    
    def _step_5_late_pregame_checks(self):
        """Step 5: Late pregame final checks."""
        self.logger.info("Step 5: Late pregame final checks...")
        
        # Get games starting within 30-90 minutes
        upcoming_games = self._get_upcoming_games(minutes_ahead=90, minutes_behind=30)
        
        for game in upcoming_games:
            # Final news sweep
            self._final_news_sweep(game)
            
            # Check for sharp money indicators
            self._check_sharp_money_indicators(game)
            
            # Correlated-leg safety check
            self._check_correlated_legs(game)
        
        self.logger.info(f"Step 5 completed: {len(upcoming_games)} games checked")
    
    def _step_6_place_bets(self):
        """Step 6: Place bets using risk controls."""
        self.logger.info("Step 6: Placing bets with risk controls...")
        
        # Get high-priority watchlist items
        high_priority_items = self.watchlist_manager.get_high_priority_items(10)
        
        for item in high_priority_items:
            # Check risk limits
            is_valid, violations = self.risk_manager.check_risk_limits(
                self.data_manager.bankroll_manager, 
                item.projection.expected_value * 100  # Convert to stake amount
            )
            
            if not is_valid:
                self.logger.warning(f"Risk limit violation for {item.item_id}: {violations}")
                continue
            
            # Calculate optimal stake
            position_sizing = self.kelly_calculator.calculate_position_size(
                item.projection, 
                self.data_manager.bankroll_manager
            )
            
            if position_sizing.recommended_stake > 0:
                # Place bet
                bet_ticket = self._place_bet(item, position_sizing.recommended_stake)
                
                if bet_ticket:
                    self.active_bets.append(bet_ticket)
                    self.watchlist_manager.mark_item_as_bet_placed(item.item_id)
                    
                    self.logger.info(f"Bet placed: {bet_ticket.ticket_id} for ${position_sizing.recommended_stake:.2f}")
        
        self.logger.info(f"Step 6 completed: {len([b for b in self.active_bets if b.placed_at.date() == datetime.now().date()])} bets placed today")
    
    def _step_7_live_monitoring(self):
        """Step 7: Live market and in-game adjustments."""
        self.logger.info("Step 7: Live monitoring and adjustments...")
        
        # Monitor active bets
        for bet in self.active_bets:
            if bet.status == "pending":
                # Check for live hedging opportunities
                self._check_hedging_opportunities(bet)
                
                # Monitor line movements
                self._monitor_line_movements(bet)
        
        self.logger.info("Step 7 completed: Live monitoring updated")
    
    def _update_odds_data(self):
        """Update odds data from all sources."""
        try:
            # Get NBA events
            events = self.odds_aggregator.get_nba_events()
            
            for event in events:
                # Update odds cache
                self.odds_aggregator.update_odds_cache(event['id'])
                
                # Track line movements
                cached_odds = self.odds_aggregator.get_cached_odds(event['id'])
                for market_id, odds_list in cached_odds.items():
                    for odds in odds_list:
                        self.line_movement_tracker.track_movement(market_id, odds)
            
            self.last_update['odds'] = datetime.now()
            self.logger.info(f"Updated odds for {len(events)} events")
            
        except Exception as e:
            self.logger.error(f"Error updating odds data: {e}")
    
    def _update_injury_data(self):
        """Update injury and lineup data."""
        try:
            # Update injury database
            self.injury_monitor.update_injury_database()
            
            # Get new injuries
            new_injuries = self.injury_monitor.fetch_nba_injuries()
            
            for injury in new_injuries:
                self.data_manager.add_injury_report(injury)
            
            self.last_update['injuries'] = datetime.now()
            self.logger.info(f"Updated injury data: {len(new_injuries)} new reports")
            
        except Exception as e:
            self.logger.error(f"Error updating injury data: {e}")
    
    def _update_lineup_data(self):
        """Update lineup data."""
        try:
            for game in self.current_games:
                lineup_info = self.injury_monitor.fetch_team_lineups(game['game_id'])
                
                if lineup_info:
                    # Analyze lineup changes
                    old_lineup = self.data_manager.lineup_data.get(game['game_id'])
                    if old_lineup:
                        changes = self.lineup_analyzer.analyze_lineup_change(old_lineup, lineup_info)
                        
                        # Update projections based on lineup changes
                        self._adjust_projections_for_lineup_changes(game, changes)
                    
                    self.data_manager.lineup_data[game['game_id']] = lineup_info
            
            self.last_update['lineups'] = datetime.now()
            self.logger.info("Updated lineup data")
            
        except Exception as e:
            self.logger.error(f"Error updating lineup data: {e}")
    
    def _update_team_ratings(self):
        """Update team ratings and power ratings."""
        try:
            # This would integrate with team rating calculation system
            # For now, we'll use placeholder data
            
            self.last_update['team_ratings'] = datetime.now()
            self.logger.info("Updated team ratings")
            
        except Exception as e:
            self.logger.error(f"Error updating team ratings: {e}")
    
    def _update_model_projections(self):
        """Update model projections for all active games."""
        try:
            for game in self.current_games:
                # Get team ratings
                home_rating = self.data_manager.get_team_rating(game['home_team_id'])
                away_rating = self.data_manager.get_team_rating(game['away_team_id'])
                
                if home_rating and away_rating:
                    # Calculate projections
                    projections = self._calculate_game_projections(game, home_rating, away_rating)
                    
                    # Store projections
                    for projection in projections:
                        self.data_manager.add_model_projection(projection)
            
            self.last_update['projections'] = datetime.now()
            self.logger.info("Updated model projections")
            
        except Exception as e:
            self.logger.error(f"Error updating model projections: {e}")
    
    def _update_watchlist(self):
        """Update watchlist with new opportunities."""
        try:
            # Get all current projections
            all_projections = list(self.data_manager.model_projections.values())
            
            # Get current odds
            all_odds = []
            for event in self.odds_aggregator.get_nba_events():
                cached_odds = self.odds_aggregator.get_cached_odds(event['id'])
                for odds_list in cached_odds.values():
                    all_odds.extend(odds_list)
            
            # Get game info
            game_info = {game['game_id']: game for game in self.current_games}
            
            # Update watchlist
            self.watchlist_manager.update_watchlist(
                all_projections, 
                [],  # Parlays would be added separately
                all_odds, 
                game_info
            )
            
            self.last_update['watchlist'] = datetime.now()
            self.logger.info("Updated watchlist")
            
        except Exception as e:
            self.logger.error(f"Error updating watchlist: {e}")
    
    def _check_risk_limits(self):
        """Check current risk limits and exposure."""
        try:
            # Take bankroll snapshot
            self.risk_manager.take_bankroll_snapshot(self.data_manager.bankroll_manager)
            
            # Generate risk report
            risk_report = self.risk_manager.get_risk_report(self.data_manager.bankroll_manager)
            
            # Check for warnings
            if risk_report['warnings']:
                for warning in risk_report['warnings']:
                    self.logger.warning(f"Risk warning: {warning}")
            
            self.logger.info("Risk limits checked")
            
        except Exception as e:
            self.logger.error(f"Error checking risk limits: {e}")
    
    def _take_bankroll_snapshot(self):
        """Take bankroll snapshot for tracking."""
        try:
            self.betting_logger.take_performance_snapshot(
                self.data_manager.bankroll_manager,
                self.data_manager.performance_metrics
            )
            
            self.logger.info("Bankroll snapshot taken")
            
        except Exception as e:
            self.logger.error(f"Error taking bankroll snapshot: {e}")
    
    def _generate_daily_report(self):
        """Generate daily performance report."""
        try:
            # Analyze performance for today
            start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = datetime.now()
            
            analysis = self.performance_analyzer.analyze_performance(start_date, end_date)
            
            # Generate report
            report = self.report_generator.generate_performance_report(analysis)
            
            # Save report
            report_filename = f"daily_report_{datetime.now().strftime('%Y%m%d')}.txt"
            with open(report_filename, 'w') as f:
                f.write(report)
            
            self.logger.info(f"Daily report generated: {report_filename}")
            
        except Exception as e:
            self.logger.error(f"Error generating daily report: {e}")
    
    def _generate_weekly_report(self):
        """Generate weekly performance report."""
        try:
            # Analyze performance for the week
            start_date = datetime.now() - timedelta(days=7)
            end_date = datetime.now()
            
            analysis = self.performance_analyzer.analyze_performance(start_date, end_date)
            
            # Generate report
            report = self.report_generator.generate_performance_report(analysis)
            
            # Save report
            report_filename = f"weekly_report_{datetime.now().strftime('%Y%m%d')}.txt"
            with open(report_filename, 'w') as f:
                f.write(report)
            
            self.logger.info(f"Weekly report generated: {report_filename}")
            
        except Exception as e:
            self.logger.error(f"Error generating weekly report: {e}")
    
    def _cleanup_old_data(self):
        """Clean up old data to maintain performance."""
        try:
            # This would implement data cleanup logic
            self.logger.info("Old data cleanup completed")
            
        except Exception as e:
            self.logger.error(f"Error cleaning up old data: {e}")
    
    def _backup_data(self):
        """Backup system data."""
        try:
            # Backup configuration
            self.config_manager.create_backup()
            
            # Backup betting data
            self.data_manager.save_to_file(f"backup_betting_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
            
            self.logger.info("Data backup completed")
            
        except Exception as e:
            self.logger.error(f"Error backing up data: {e}")
    
    # Helper methods
    def _get_current_games(self) -> List[Dict]:
        """Get current NBA games."""
        events = self.odds_aggregator.get_nba_events()
        games = []
        
        for event in events:
            game = {
                'game_id': event['id'],
                'home_team': event['home_team'],
                'away_team': event['away_team'],
                'home_team_id': self._get_team_id(event['home_team']),
                'away_team_id': self._get_team_id(event['away_team']),
                'game_date': datetime.fromisoformat(event['commence_time'].replace('Z', '+00:00')),
                'venue': 'N/A'
            }
            games.append(game)
        
        return games
    
    def _get_team_id(self, team_name: str) -> str:
        """Get team ID from team name."""
        # This would use the team mapping from models.py
        return "1610612744"  # Placeholder
    
    def _is_midday_period(self) -> bool:
        """Check if current time is in midday period (1-3 hours before games)."""
        current_time = datetime.now()
        
        for game in self.current_games:
            time_to_game = game['game_date'] - current_time
            if timedelta(hours=1) <= time_to_game <= timedelta(hours=3):
                return True
        
        return False
    
    def _get_upcoming_games(self, minutes_ahead: int = 90, minutes_behind: int = 30) -> List[Dict]:
        """Get games starting within specified time window."""
        current_time = datetime.now()
        upcoming_games = []
        
        for game in self.current_games:
            time_to_game = game['game_date'] - current_time
            if timedelta(minutes=minutes_behind) <= time_to_game <= timedelta(minutes=minutes_ahead):
                upcoming_games.append(game)
        
        return upcoming_games
    
    def _calculate_game_projections(self, game: Dict, home_rating, away_rating) -> List:
        """Calculate model projections for a game."""
        # This would implement the actual projection calculation
        # For now, return empty list
        return []
    
    def _calculate_expected_value(self, probability: float, decimal_odds: float) -> float:
        """Calculate expected value."""
        return (probability * decimal_odds) - 1
    
    def _place_bet(self, watchlist_item, stake_amount: float):
        """Place a bet based on watchlist item."""
        # This would implement actual bet placement
        # For now, return None
        return None
    
    def _update_watchlist_with_games(self, high_priority_games: List[Dict]):
        """Update watchlist with high-priority games."""
        for game_data in high_priority_games:
            for projection in game_data['projections']:
                # Add to watchlist
                self.watchlist_manager.add_single_market(
                    projection, 
                    None,  # Would need market odds
                    game_data['game']
                )
    
    def _adjust_projections_for_injury(self, injury_impact):
        """Adjust projections based on injury impact."""
        # This would implement injury impact adjustments
        pass
    
    def _adjust_projections_for_lineup_changes(self, game: Dict, changes: Dict):
        """Adjust projections based on lineup changes."""
        # This would implement lineup change adjustments
        pass
    
    def _build_parlay_candidates(self) -> List:
        """Build parlay candidates from current opportunities."""
        # This would implement parlay building logic
        return []
    
    def _final_news_sweep(self, game: Dict):
        """Perform final news sweep for a game."""
        # This would implement final news checking
        pass
    
    def _check_sharp_money_indicators(self, game: Dict):
        """Check for sharp money indicators."""
        # This would implement sharp money detection
        pass
    
    def _check_correlated_legs(self, game: Dict):
        """Check correlated legs for safety."""
        # This would implement correlation checking
        pass
    
    def _check_hedging_opportunities(self, bet):
        """Check for live hedging opportunities."""
        # This would implement hedging logic
        pass
    
    def _monitor_line_movements(self, bet):
        """Monitor line movements for active bets."""
        # This would implement line movement monitoring
        pass


# Example usage
if __name__ == "__main__":
    # Create and start the betting system
    orchestrator = BettingSystemOrchestrator()
    
    try:
        orchestrator.start()
    except KeyboardInterrupt:
        print("\nShutting down...")
        orchestrator.stop()
    except Exception as e:
        print(f"System error: {e}")
        orchestrator.stop()

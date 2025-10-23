#!/usr/bin/env python3
"""
Professional Sports Betting System - Main Entry Point
Complete implementation of the Vegas professional betting workflow.
"""

import sys
import argparse
import logging
from datetime import datetime
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from main_orchestrator import BettingSystemOrchestrator
from config_system import ConfigManager
from betting_logger import BettingLogger, PerformanceAnalyzer, ReportGenerator


def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration."""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('betting_system.log')
        ]
    )


def run_system(config_file: str = "betting_config.json", log_level: str = "INFO"):
    """Run the complete betting system."""
    setup_logging(log_level)
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 80)
    logger.info("PROFESSIONAL SPORTS BETTING SYSTEM")
    logger.info("=" * 80)
    logger.info(f"Starting at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Configuration: {config_file}")
    logger.info(f"Log level: {log_level}")
    logger.info("=" * 80)
    
    try:
        # Create and start the betting system
        orchestrator = BettingSystemOrchestrator(config_file)
        orchestrator.start()
        
    except KeyboardInterrupt:
        logger.info("Received interrupt signal, shutting down gracefully...")
        orchestrator.stop()
        
    except Exception as e:
        logger.error(f"System error: {e}", exc_info=True)
        if 'orchestrator' in locals():
            orchestrator.stop()
        sys.exit(1)


def run_analysis(start_date: str, end_date: str, output_file: str = None):
    """Run performance analysis for a date range."""
    setup_logging("INFO")
    logger = logging.getLogger(__name__)
    
    logger.info("Running performance analysis...")
    
    try:
        from datetime import datetime
        
        # Parse dates
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        
        # Create components
        logger = BettingLogger()
        analyzer = PerformanceAnalyzer(logger)
        report_generator = ReportGenerator(analyzer)
        
        # Analyze performance
        analysis = analyzer.analyze_performance(start_dt, end_dt)
        
        # Generate report
        report = report_generator.generate_performance_report(analysis)
        
        # Output report
        if output_file:
            with open(output_file, 'w') as f:
                f.write(report)
            logger.info(f"Report saved to: {output_file}")
        else:
            print(report)
        
        # Generate CSV report
        csv_file = report_generator.generate_csv_report(analysis)
        logger.info(f"CSV report saved to: {csv_file}")
        
    except Exception as e:
        logger.error(f"Analysis error: {e}", exc_info=True)
        sys.exit(1)


def run_backtest(config_file: str = "betting_config.json"):
    """Run system backtest."""
    setup_logging("INFO")
    logger = logging.getLogger(__name__)
    
    logger.info("Running system backtest...")
    
    try:
        # This would implement backtesting logic
        # For now, just show placeholder
        logger.info("Backtest functionality not yet implemented")
        
    except Exception as e:
        logger.error(f"Backtest error: {e}", exc_info=True)
        sys.exit(1)


def show_status():
    """Show system status and configuration."""
    setup_logging("INFO")
    logger = logging.getLogger(__name__)
    
    try:
        # Load configuration
        config_manager = ConfigManager()
        
        print("=" * 80)
        print("BETTING SYSTEM STATUS")
        print("=" * 80)
        print(f"Configuration file: {config_manager.config_file}")
        print(f"System version: {config_manager.get_config('system', 'version')}")
        print(f"Environment: {config_manager.get_config('system', 'environment')}")
        print()
        
        # Bankroll status
        bankroll_config = config_manager.get_config("bankroll")
        print("BANKROLL CONFIGURATION:")
        print(f"  Initial bankroll: ${bankroll_config.initial_bankroll:,.2f}")
        print(f"  Max daily exposure: {bankroll_config.max_daily_exposure_percent:.1%}")
        print(f"  Max single bet: {bankroll_config.max_single_bet_percent:.1%}")
        print(f"  Kelly multiplier: {bankroll_config.kelly_fraction_multiplier:.2f}")
        print()
        
        # Model configuration
        model_config = config_manager.get_config("model")
        print("MODEL CONFIGURATION:")
        print(f"  Min edge percentage: {model_config.min_edge_percentage:.1f}%")
        print(f"  Min confidence level: {model_config.min_confidence_level:.1f}%")
        print(f"  Min expected value: {model_config.min_expected_value:.3f}")
        print()
        
        # Watchlist configuration
        watchlist_config = config_manager.get_config("watchlist")
        print("WATCHLIST CONFIGURATION:")
        print(f"  Min edge percentage: {watchlist_config.min_edge_percentage:.1f}%")
        print(f"  Min confidence level: {watchlist_config.min_confidence_level:.1f}%")
        print(f"  Preferred markets: {len(watchlist_config.preferred_markets)}")
        print()
        
        # Data sources
        data_config = config_manager.get_config("data_sources")
        print("DATA SOURCES:")
        print(f"  Odds API configured: {'Yes' if data_config.odds_api_key else 'No'}")
        print(f"  Update intervals: {data_config.odds_update_interval}s odds, {data_config.injury_update_interval}s injuries")
        print()
        
        # Validate configuration
        issues = config_manager.validate_config()
        if issues:
            print("CONFIGURATION ISSUES:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("Configuration is valid ✓")
        
        print("=" * 80)
        
    except Exception as e:
        logger.error(f"Status error: {e}", exc_info=True)
        sys.exit(1)


def main():
    """Main entry point with command line interface."""
    parser = argparse.ArgumentParser(
        description="Professional Sports Betting System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py run                           # Run the betting system
  python main.py run --config custom.json     # Run with custom config
  python main.py analyze 2024-01-01 2024-01-31  # Analyze performance
  python main.py status                       # Show system status
  python main.py backtest                     # Run backtest
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Run the betting system')
    run_parser.add_argument('--config', default='betting_config.json', 
                          help='Configuration file path')
    run_parser.add_argument('--log-level', default='INFO', 
                          choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                          help='Logging level')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Run performance analysis')
    analyze_parser.add_argument('start_date', help='Start date (YYYY-MM-DD)')
    analyze_parser.add_argument('end_date', help='End date (YYYY-MM-DD)')
    analyze_parser.add_argument('--output', help='Output file path')
    
    # Status command
    subparsers.add_parser('status', help='Show system status')
    
    # Backtest command
    backtest_parser = subparsers.add_parser('backtest', help='Run system backtest')
    backtest_parser.add_argument('--config', default='betting_config.json',
                               help='Configuration file path')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == 'run':
        run_system(args.config, args.log_level)
    elif args.command == 'analyze':
        run_analysis(args.start_date, args.end_date, args.output)
    elif args.command == 'status':
        show_status()
    elif args.command == 'backtest':
        run_backtest(args.config)


if __name__ == "__main__":
    main()

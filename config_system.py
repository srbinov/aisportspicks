"""
Professional Sports Betting System - Configuration System
Centralized configuration management for all system parameters.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, field, asdict
from pathlib import Path

from models import MarketType, BetType, Bookmaker


@dataclass
class BankrollConfig:
    """Bankroll management configuration."""
    initial_bankroll: float = 10000.0
    max_daily_exposure_percent: float = 0.15  # 15% of bankroll
    max_weekly_exposure_percent: float = 0.30  # 30% of bankroll
    max_single_bet_percent: float = 0.05  # 5% of bankroll
    max_parlay_stake_percent: float = 0.03  # 3% of bankroll
    min_bet_size: float = 10.0
    max_bet_size: float = 1000.0
    kelly_fraction_multiplier: float = 0.25  # Fractional Kelly
    stop_loss_percent: float = 0.20  # Stop at 20% drawdown
    max_consecutive_losses: int = 5
    bankroll_reset_daily: bool = True
    bankroll_reset_time: str = "00:00"  # HH:MM format


@dataclass
class RiskLimitsConfig:
    """Risk management limits and constraints."""
    max_correlation_exposure: float = 0.10  # 10% of bankroll in correlated bets
    max_portfolio_variance: float = 0.05  # Maximum portfolio variance
    max_drawdown_period: int = 30  # Days to calculate drawdown over
    volatility_threshold: float = 0.15  # Maximum acceptable volatility
    var_confidence_level: float = 0.95  # Value at Risk confidence level
    stress_test_scenarios: List[Dict] = field(default_factory=lambda: [
        {"name": "market_crash", "probability": 0.01, "impact": -0.30},
        {"name": "model_failure", "probability": 0.05, "impact": -0.15},
        {"name": "bookmaker_limits", "probability": 0.10, "impact": -0.10}
    ])


@dataclass
class ModelConfig:
    """Model parameters and thresholds."""
    # Edge detection thresholds
    min_edge_percentage: float = 3.0
    min_confidence_level: float = 60.0
    min_expected_value: float = 0.05
    max_line_volatility: float = 0.1
    
    # Model weights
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
    
    # Model ensemble weights
    ensemble_weights: List[float] = field(default_factory=lambda: [0.4, 0.3, 0.3])
    
    # Calibration parameters
    calibration_window_days: int = 30
    min_calibration_samples: int = 50
    calibration_update_frequency: int = 7  # Days


@dataclass
class WatchlistConfig:
    """Watchlist and alerting configuration."""
    # Criteria for watchlist inclusion
    min_edge_percentage: float = 3.0
    min_confidence_level: float = 60.0
    min_expected_value: float = 0.05
    max_line_volatility: float = 0.1
    
    # Time constraints
    min_games_remaining_hours: int = 2
    max_games_remaining_hours: int = 24
    
    # Preferred markets
    preferred_markets: List[MarketType] = field(default_factory=lambda: [
        MarketType.MONEYLINE, MarketType.SPREAD, MarketType.TOTAL,
        MarketType.PLAYER_POINTS, MarketType.PLAYER_REBOUNDS, MarketType.PLAYER_ASSISTS
    ])
    
    # Exclusions
    excluded_teams: List[str] = field(default_factory=list)
    excluded_players: List[str] = field(default_factory=list)
    
    # Alert thresholds
    alert_edge_increase: float = 2.0  # Alert if edge increases by 2%
    alert_edge_decrease: float = 2.0  # Alert if edge decreases by 2%
    alert_expiring_hours: int = 1  # Alert when 1 hour remaining
    
    # Priority scoring weights
    priority_weights: Dict[str, float] = field(default_factory=lambda: {
        "edge_percentage": 0.3,
        "expected_value": 0.25,
        "confidence_level": 0.2,
        "time_urgency": 0.15,
        "market_type": 0.1
    })


@dataclass
class ParlayConfig:
    """Parlay configuration and constraints."""
    # Leg constraints
    max_legs: int = 3
    min_legs: int = 2
    min_edge_per_leg: float = 2.0
    min_combined_ev: float = 0.05
    
    # Correlation limits
    max_correlation_risk: float = 0.5
    correlation_penalty_factor: float = 0.5
    
    # Bookmaker rules
    bookmaker_rules: Dict[str, Dict] = field(default_factory=lambda: {
        "fanduel": {
            "max_legs": 10,
            "min_legs": 2,
            "max_stake": 10000,
            "min_stake": 1,
            "allowed_correlations": ["different_games"]
        },
        "draftkings": {
            "max_legs": 12,
            "min_legs": 2,
            "max_stake": 10000,
            "min_stake": 1,
            "allowed_correlations": ["different_games"]
        },
        "betmgm": {
            "max_legs": 8,
            "min_legs": 2,
            "max_stake": 5000,
            "min_stake": 1,
            "allowed_correlations": ["different_games"]
        }
    })
    
    # Optimization parameters
    max_parlay_candidates: int = 20
    portfolio_allocation_limit: float = 0.10  # Max 10% of bankroll in parlays


@dataclass
class DataSourceConfig:
    """Data source configuration."""
    # API configurations
    odds_api_key: str = "ef07aa01aee4bd21a6f36a933729d6dc"
    odds_api_base_url: str = "https://api.the-odds-api.com/v4"
    odds_api_rate_limit: float = 1.0  # Seconds between requests
    
    # ESPN API
    espn_base_url: str = "http://site.api.espn.com/apis/site/v2/sports/basketball/nba"
    espn_rate_limit: float = 0.5
    
    # NBA.com API
    nba_base_url: str = "https://stats.nba.com/stats"
    nba_rate_limit: float = 0.3
    
    # Data update intervals
    odds_update_interval: int = 300  # 5 minutes
    injury_update_interval: int = 600  # 10 minutes
    lineup_update_interval: int = 900  # 15 minutes
    team_rating_update_interval: int = 3600  # 1 hour
    
    # Cache settings
    cache_duration: int = 300  # 5 minutes
    max_cache_size: int = 1000  # Maximum cached items


@dataclass
class AlertConfig:
    """Alert and notification configuration."""
    # Alert channels
    enable_email_alerts: bool = False
    enable_sms_alerts: bool = False
    enable_webhook_alerts: bool = False
    enable_console_alerts: bool = True
    
    # Email configuration
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    email_username: str = ""
    email_password: str = ""
    email_recipients: List[str] = field(default_factory=list)
    
    # SMS configuration
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_number: str = ""
    sms_recipients: List[str] = field(default_factory=list)
    
    # Webhook configuration
    webhook_urls: List[str] = field(default_factory=list)
    
    # Alert thresholds
    critical_alerts: List[str] = field(default_factory=lambda: [
        "stop_loss_triggered",
        "max_consecutive_losses",
        "daily_exposure_limit",
        "critical_injury"
    ])
    
    high_priority_alerts: List[str] = field(default_factory=lambda: [
        "new_high_edge_opportunity",
        "parlay_opportunity",
        "line_movement",
        "injury_update"
    ])


@dataclass
class SystemConfig:
    """Main system configuration."""
    # System identification
    system_name: str = "Professional Sports Betting System"
    version: str = "1.0.0"
    environment: str = "development"  # development, staging, production
    
    # Logging configuration
    log_level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    log_file: str = "betting_system.log"
    log_max_size: int = 10485760  # 10MB
    log_backup_count: int = 5
    
    # Database configuration
    database_path: str = "betting_log.db"
    backup_frequency: int = 24  # Hours
    backup_retention_days: int = 30
    
    # Performance monitoring
    enable_performance_monitoring: bool = True
    performance_metrics_interval: int = 300  # 5 minutes
    memory_usage_threshold: float = 0.8  # 80% memory usage
    cpu_usage_threshold: float = 0.8  # 80% CPU usage
    
    # Security settings
    enable_api_authentication: bool = False
    api_key: str = ""
    rate_limiting_enabled: bool = True
    max_requests_per_minute: int = 60


@dataclass
class BettingSystemConfig:
    """Complete betting system configuration."""
    bankroll: BankrollConfig = field(default_factory=BankrollConfig)
    risk_limits: RiskLimitsConfig = field(default_factory=RiskLimitsConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    watchlist: WatchlistConfig = field(default_factory=WatchlistConfig)
    parlay: ParlayConfig = field(default_factory=ParlayConfig)
    data_sources: DataSourceConfig = field(default_factory=DataSourceConfig)
    alerts: AlertConfig = field(default_factory=AlertConfig)
    system: SystemConfig = field(default_factory=SystemConfig)
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)
    config_version: str = "1.0.0"


class ConfigManager:
    """Configuration management system."""
    
    def __init__(self, config_file: str = "betting_config.json"):
        self.config_file = Path(config_file)
        self.config = BettingSystemConfig()
        self.load_config()
    
    def load_config(self):
        """Load configuration from file."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)
                
                # Convert to config objects
                self.config = self._dict_to_config(config_data)
                print(f"Loaded configuration from {self.config_file}")
                
            except Exception as e:
                print(f"Error loading config: {e}")
                print("Using default configuration")
        else:
            print(f"Config file {self.config_file} not found, using defaults")
            self.save_config()  # Create default config file
    
    def save_config(self):
        """Save configuration to file."""
        try:
            config_data = self._config_to_dict(self.config)
            config_data['last_updated'] = datetime.now().isoformat()
            
            with open(self.config_file, 'w') as f:
                json.dump(config_data, f, indent=2, default=str)
            
            print(f"Configuration saved to {self.config_file}")
            
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def _config_to_dict(self, config: BettingSystemConfig) -> Dict:
        """Convert config object to dictionary."""
        config_dict = asdict(config)
        
        # Convert datetime objects to ISO strings
        config_dict['created_at'] = config.created_at.isoformat()
        config_dict['last_updated'] = config.last_updated.isoformat()
        
        # Convert enum objects to strings
        if 'preferred_markets' in config_dict.get('watchlist', {}):
            config_dict['watchlist']['preferred_markets'] = [
                mt.value for mt in config.watchlist.preferred_markets
            ]
        
        return config_dict
    
    def _dict_to_config(self, config_dict: Dict) -> BettingSystemConfig:
        """Convert dictionary to config object."""
        # Convert string enums back to enum objects
        if 'watchlist' in config_dict and 'preferred_markets' in config_dict['watchlist']:
            config_dict['watchlist']['preferred_markets'] = [
                MarketType(mt) for mt in config_dict['watchlist']['preferred_markets']
            ]
        
        # Convert ISO strings back to datetime objects
        if 'created_at' in config_dict:
            config_dict['created_at'] = datetime.fromisoformat(config_dict['created_at'])
        if 'last_updated' in config_dict:
            config_dict['last_updated'] = datetime.fromisoformat(config_dict['last_updated'])
        
        return BettingSystemConfig(**config_dict)
    
    def update_config(self, section: str, updates: Dict[str, Any]):
        """Update specific configuration section."""
        if not hasattr(self.config, section):
            raise ValueError(f"Invalid configuration section: {section}")
        
        section_config = getattr(self.config, section)
        
        for key, value in updates.items():
            if hasattr(section_config, key):
                setattr(section_config, key, value)
            else:
                print(f"Warning: Unknown configuration key {key} in section {section}")
        
        self.config.last_updated = datetime.now()
        self.save_config()
    
    def get_config(self, section: str = None, key: str = None) -> Any:
        """Get configuration value."""
        if section is None:
            return self.config
        
        if not hasattr(self.config, section):
            raise ValueError(f"Invalid configuration section: {section}")
        
        section_config = getattr(self.config, section)
        
        if key is None:
            return section_config
        
        if not hasattr(section_config, key):
            raise ValueError(f"Invalid configuration key: {key} in section {section}")
        
        return getattr(section_config, key)
    
    def validate_config(self) -> List[str]:
        """Validate configuration and return any issues."""
        issues = []
        
        # Validate bankroll config
        if self.config.bankroll.initial_bankroll <= 0:
            issues.append("Initial bankroll must be positive")
        
        if self.config.bankroll.max_daily_exposure_percent > 1.0:
            issues.append("Max daily exposure cannot exceed 100%")
        
        if self.config.bankroll.kelly_fraction_multiplier <= 0 or self.config.bankroll.kelly_fraction_multiplier > 1.0:
            issues.append("Kelly fraction multiplier must be between 0 and 1")
        
        # Validate model config
        if self.config.model.min_edge_percentage < 0:
            issues.append("Minimum edge percentage cannot be negative")
        
        if self.config.model.min_confidence_level < 0 or self.config.model.min_confidence_level > 100:
            issues.append("Minimum confidence level must be between 0 and 100")
        
        # Validate parlay config
        if self.config.parlay.max_legs < self.config.parlay.min_legs:
            issues.append("Max legs cannot be less than min legs")
        
        # Validate data source config
        if not self.config.data_sources.odds_api_key:
            issues.append("Odds API key is required")
        
        return issues
    
    def create_backup(self, backup_name: str = None):
        """Create configuration backup."""
        if backup_name is None:
            backup_name = f"config_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        backup_path = self.config_file.parent / "backups" / backup_name
        backup_path.parent.mkdir(exist_ok=True)
        
        config_data = self._config_to_dict(self.config)
        
        with open(backup_path, 'w') as f:
            json.dump(config_data, f, indent=2, default=str)
        
        print(f"Configuration backup created: {backup_path}")
        return backup_path
    
    def restore_backup(self, backup_path: str):
        """Restore configuration from backup."""
        backup_file = Path(backup_path)
        
        if not backup_file.exists():
            raise FileNotFoundError(f"Backup file not found: {backup_path}")
        
        try:
            with open(backup_file, 'r') as f:
                config_data = json.load(f)
            
            self.config = self._dict_to_config(config_data)
            self.save_config()
            
            print(f"Configuration restored from {backup_path}")
            
        except Exception as e:
            raise ValueError(f"Error restoring backup: {e}")
    
    def export_config(self, format_type: str = "json") -> str:
        """Export configuration in specified format."""
        if format_type == "json":
            return json.dumps(self._config_to_dict(self.config), indent=2, default=str)
        else:
            raise ValueError(f"Unsupported export format: {format_type}")
    
    def import_config(self, config_data: str, format_type: str = "json"):
        """Import configuration from string."""
        if format_type == "json":
            config_dict = json.loads(config_data)
            self.config = self._dict_to_config(config_dict)
            self.save_config()
        else:
            raise ValueError(f"Unsupported import format: {format_type}")


class EnvironmentConfig:
    """Environment-specific configuration management."""
    
    def __init__(self, config_manager: ConfigManager):
        self.config_manager = config_manager
        self.environment = os.getenv('BETTING_ENV', 'development')
    
    def load_environment_config(self):
        """Load environment-specific configuration."""
        if self.environment == "production":
            self._load_production_config()
        elif self.environment == "staging":
            self._load_staging_config()
        else:
            self._load_development_config()
    
    def _load_production_config(self):
        """Load production configuration."""
        # More conservative settings for production
        self.config_manager.update_config("bankroll", {
            "kelly_fraction_multiplier": 0.15,  # More conservative Kelly
            "max_daily_exposure_percent": 0.10,  # Lower daily exposure
            "stop_loss_percent": 0.15  # Lower stop loss
        })
        
        self.config_manager.update_config("model", {
            "min_edge_percentage": 4.0,  # Higher edge requirement
            "min_confidence_level": 70.0  # Higher confidence requirement
        })
        
        self.config_manager.update_config("system", {
            "environment": "production",
            "log_level": "WARNING",
            "enable_performance_monitoring": True
        })
    
    def _load_staging_config(self):
        """Load staging configuration."""
        self.config_manager.update_config("bankroll", {
            "kelly_fraction_multiplier": 0.20,
            "max_daily_exposure_percent": 0.12
        })
        
        self.config_manager.update_config("system", {
            "environment": "staging",
            "log_level": "INFO"
        })
    
    def _load_development_config(self):
        """Load development configuration."""
        self.config_manager.update_config("bankroll", {
            "kelly_fraction_multiplier": 0.25,
            "max_daily_exposure_percent": 0.15,
            "initial_bankroll": 1000.0  # Smaller bankroll for testing
        })
        
        self.config_manager.update_config("system", {
            "environment": "development",
            "log_level": "DEBUG"
        })


# Example usage
if __name__ == "__main__":
    # Create configuration manager
    config_manager = ConfigManager()
    
    # Validate configuration
    issues = config_manager.validate_config()
    if issues:
        print("Configuration issues found:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("Configuration is valid")
    
    # Update some settings
    config_manager.update_config("bankroll", {
        "initial_bankroll": 15000.0,
        "kelly_fraction_multiplier": 0.20
    })
    
    config_manager.update_config("model", {
        "min_edge_percentage": 3.5,
        "min_confidence_level": 65.0
    })
    
    # Get configuration values
    bankroll_config = config_manager.get_config("bankroll")
    print(f"Initial bankroll: ${bankroll_config.initial_bankroll}")
    print(f"Kelly multiplier: {bankroll_config.kelly_fraction_multiplier}")
    
    min_edge = config_manager.get_config("model", "min_edge_percentage")
    print(f"Minimum edge percentage: {min_edge}%")
    
    # Create backup
    backup_path = config_manager.create_backup()
    print(f"Backup created: {backup_path}")
    
    # Export configuration
    config_json = config_manager.export_config("json")
    print(f"Exported configuration ({len(config_json)} characters)")
    
    # Load environment-specific config
    env_config = EnvironmentConfig(config_manager)
    env_config.load_environment_config()
    
    print(f"Environment: {config_manager.get_config('system', 'environment')}")
    print(f"Log level: {config_manager.get_config('system', 'log_level')}")

# Professional Sports Betting System

A comprehensive, professional-grade sports betting system implementing the complete Vegas professional betting workflow. This system provides sophisticated edge detection, risk management, and automated betting capabilities for NBA markets.

## 🎯 System Overview

This system implements the step-by-step process used by professional Vegas sports bettors:

1. **Model & Data Updates** - Team ratings, player usage, injury adjustments
2. **High-Priority Flagging** - Edge detection with 3%+ thresholds
3. **Injury & Lineup Monitoring** - Real-time updates and impact analysis
4. **Line Shopping** - Multi-book odds aggregation and best price finding
5. **Parlay Assembly** - Correlation detection and EV optimization
6. **Risk Management** - Kelly criterion staking with fractional Kelly
7. **Bet Placement** - Automated execution with risk controls
8. **Live Monitoring** - In-game adjustments and hedging opportunities
9. **Performance Tracking** - Comprehensive analytics and reporting

## 🏗️ System Architecture

### Core Components

- **Data Models** (`models.py`) - Centralized data structures and management
- **Odds Aggregator** (`odds_aggregator.py`) - Multi-book line shopping
- **Probability Models** (`probability_models.py`) - Edge detection and projections
- **Parlay Engine** (`parlay_engine.py`) - Correlation detection and optimization
- **Kelly System** (`kelly_system.py`) - Advanced position sizing and risk management
- **Injury Tracker** (`injury_tracker.py`) - Real-time injury and lineup monitoring
- **Watchlist System** (`watchlist_system.py`) - High-priority opportunity flagging
- **Betting Logger** (`betting_logger.py`) - Performance tracking and analytics
- **Configuration System** (`config_system.py`) - Centralized parameter management
- **Main Orchestrator** (`main_orchestrator.py`) - Complete workflow automation

### Key Features

- **Multi-Book Odds Aggregation** - Line shopping across FanDuel, DraftKings, BetMGM, etc.
- **Advanced Edge Detection** - 3%+ edge thresholds with confidence scoring
- **Kelly Criterion Staking** - Fractional Kelly with risk controls
- **Correlation Detection** - Parlay optimization with correlation analysis
- **Real-Time Monitoring** - Injury updates, line movements, sharp money detection
- **Comprehensive Analytics** - Performance tracking, ROI analysis, risk metrics
- **Risk Management** - Daily exposure limits, drawdown controls, stop-losses
- **Automated Workflow** - Scheduled updates, alert system, bet placement

## 🚀 Quick Start

### Installation

1. **Clone the repository:**
```bash
git clone <repository-url>
cd professional-betting-system
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure the system:**
```bash
python main.py status
```

### Basic Usage

1. **Run the complete system:**
```bash
python main.py run
```

2. **Run with custom configuration:**
```bash
python main.py run --config custom_config.json --log-level DEBUG
```

3. **Analyze performance:**
```bash
python main.py analyze 2024-01-01 2024-01-31 --output report.txt
```

4. **Check system status:**
```bash
python main.py status
```

## ⚙️ Configuration

The system uses a comprehensive configuration system with environment-specific settings:

### Bankroll Management
```json
{
  "bankroll": {
    "initial_bankroll": 10000.0,
    "max_daily_exposure_percent": 0.15,
    "max_single_bet_percent": 0.05,
    "kelly_fraction_multiplier": 0.25,
    "stop_loss_percent": 0.20
  }
}
```

### Model Parameters
```json
{
  "model": {
    "min_edge_percentage": 3.0,
    "min_confidence_level": 60.0,
    "min_expected_value": 0.05,
    "elo_weight": 0.4,
    "power_rating_weight": 0.3
  }
}
```

### Risk Limits
```json
{
  "risk_limits": {
    "max_correlation_exposure": 0.10,
    "max_portfolio_variance": 0.05,
    "volatility_threshold": 0.15,
    "var_confidence_level": 0.95
  }
}
```

## 📊 Key Metrics & Analytics

### Performance Metrics
- **ROI Percentage** - Return on investment
- **Win Rate** - Percentage of winning bets
- **Sharpe Ratio** - Risk-adjusted returns
- **Maximum Drawdown** - Largest peak-to-trough decline
- **Kelly Performance** - Actual vs expected returns
- **Profit Factor** - Gross profit / gross loss

### Risk Metrics
- **Value at Risk (VaR)** - Potential loss at confidence level
- **Correlation Risk** - Exposure to correlated bets
- **Portfolio Variance** - Overall risk measurement
- **Consecutive Loss Tracking** - Streak monitoring

### Market Analysis
- **Edge Distribution** - Edge percentages by market type
- **Bookmaker Performance** - ROI by sportsbook
- **Time-based Analysis** - Performance by time periods
- **Market Type Breakdown** - Success rates by bet type

## 🎲 Betting Markets Supported

### Primary Markets
- **Moneyline** - Win/loss betting
- **Point Spreads** - Handicap betting
- **Totals (Over/Under)** - Combined score betting
- **Player Props** - Individual player statistics

### Player Prop Types
- **Points** - Total points scored
- **Rebounds** - Total rebounds
- **Assists** - Total assists
- **PRA** - Points + Rebounds + Assists
- **Threes Made** - Three-pointers made
- **Blocks/Steals** - Defensive statistics

## 🔧 Advanced Features

### Edge Detection Algorithm
```python
# Calculate model probability vs market probability
edge_percentage = (model_probability - market_probability) * 100
expected_value = (model_probability * decimal_odds) - 1

# Only flag opportunities with 3%+ edge
if abs(edge_percentage) >= 3.0 and expected_value > 0.05:
    add_to_watchlist(opportunity)
```

### Kelly Criterion Implementation
```python
# Calculate optimal stake size
kelly_fraction = (b * p - q) / b
fractional_kelly = kelly_fraction * 0.25  # 25% of full Kelly
stake = fractional_kelly * available_bankroll
```

### Correlation Detection
```python
# Detect correlated markets
correlation_risk = calculate_correlation_risk(parlay_legs)
if correlation_risk > 0.5:
    reduce_stake_size()  # Apply correlation penalty
```

## 📈 Workflow Automation

### Scheduled Tasks
- **Every 5 minutes** - Odds data updates
- **Every 10 minutes** - Injury report updates
- **Every 15 minutes** - Lineup information updates
- **Every 30 minutes** - Model projection updates
- **Every hour** - Team rating updates
- **Daily** - Performance reports and data cleanup

### Alert System
- **Critical Alerts** - Stop loss triggered, exposure limits
- **High Priority** - New high-edge opportunities, parlay candidates
- **Medium Priority** - Line movements, injury updates
- **Low Priority** - General system notifications

## 🛡️ Risk Management

### Position Sizing
- **Kelly Criterion** - Mathematical optimal sizing
- **Fractional Kelly** - Conservative 25% of full Kelly
- **Maximum Limits** - 5% single bet, 15% daily exposure
- **Correlation Adjustments** - Reduced stakes for correlated bets

### Exposure Controls
- **Daily Limits** - Maximum 15% of bankroll at risk
- **Weekly Limits** - Maximum 30% of bankroll at risk
- **Stop Losses** - Automatic shutdown at 20% drawdown
- **Consecutive Loss Limits** - Stop after 5 consecutive losses

### Portfolio Management
- **Diversification** - Spread risk across multiple markets
- **Correlation Monitoring** - Track correlated exposure
- **Variance Control** - Limit portfolio volatility
- **Stress Testing** - Scenario analysis for extreme events

## 📋 Data Sources

### Primary APIs
- **The Odds API** - Multi-book odds aggregation
- **ESPN API** - Game schedules and injury reports
- **NBA.com API** - Player statistics and team data

### Data Update Frequencies
- **Odds** - Every 5 minutes
- **Injuries** - Every 10 minutes
- **Lineups** - Every 15 minutes
- **Team Ratings** - Every hour

## 🔍 Monitoring & Alerts

### Real-Time Monitoring
- **Line Movement Tracking** - Sharp money detection
- **Injury Updates** - Impact analysis and adjustments
- **Live Hedging** - In-game opportunity detection
- **Performance Tracking** - Real-time P&L monitoring

### Alert Channels
- **Console Output** - Real-time system logs
- **Email Alerts** - Critical notifications
- **SMS Alerts** - Urgent updates
- **Webhook Integration** - Custom integrations

## 📊 Reporting & Analytics

### Daily Reports
- **Performance Summary** - ROI, win rate, P&L
- **Risk Metrics** - Drawdown, exposure, Sharpe ratio
- **Market Analysis** - Performance by market type
- **Bookmaker Analysis** - ROI by sportsbook

### Weekly Reports
- **Trend Analysis** - Performance over time
- **Model Calibration** - Accuracy assessment
- **Risk Assessment** - Portfolio health
- **Strategy Optimization** - Parameter tuning

### Export Formats
- **Text Reports** - Human-readable summaries
- **CSV Files** - Data analysis and spreadsheet import
- **JSON Data** - Programmatic access
- **Database Storage** - SQLite for historical analysis

## 🚨 Important Disclaimers

### Legal Compliance
- **Check Local Laws** - Ensure sports betting is legal in your jurisdiction
- **Age Restrictions** - Must be 21+ in most jurisdictions
- **Responsible Gambling** - Set limits and gamble responsibly

### Risk Warnings
- **No Guarantees** - Past performance doesn't guarantee future results
- **Bankroll Management** - Never bet more than you can afford to lose
- **Model Limitations** - Models are based on historical data and assumptions
- **Market Volatility** - Sports betting involves significant risk

### System Limitations
- **Data Dependencies** - System relies on external data sources
- **API Limitations** - Rate limits and availability constraints
- **Model Accuracy** - No model is 100% accurate
- **Execution Risk** - Technical issues may affect performance

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests and documentation
5. Submit a pull request

### Code Standards
- **PEP 8** - Python style guidelines
- **Type Hints** - Use type annotations
- **Documentation** - Comprehensive docstrings
- **Testing** - Unit tests for new features

## 📞 Support

### Documentation
- **API Reference** - Complete function documentation
- **Configuration Guide** - Detailed setup instructions
- **Troubleshooting** - Common issues and solutions
- **FAQ** - Frequently asked questions

### Community
- **Issues** - Report bugs and request features
- **Discussions** - Community support and ideas
- **Wiki** - Additional documentation and guides

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **The Odds API** - For comprehensive odds data
- **ESPN** - For game schedules and injury reports
- **NBA.com** - For player and team statistics
- **Kelly Criterion** - For optimal position sizing theory
- **Professional Bettors** - For workflow insights and best practices

---

**Remember: This system is for educational and research purposes. Always gamble responsibly and within your means.**

"""
Professional Sports Betting System - Injury Tracker
Real-time injury and lineup monitoring with impact analysis.
"""

import requests
import time
from datetime import datetime, timedelta, date
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
import json
import re

from models import InjuryReport, PlayerUsage, TeamRating, GameInfo


@dataclass
class LineupInfo:
    """Starting lineup and rotation information."""
    team_id: str
    team_name: str
    game_id: str
    game_date: datetime
    starting_lineup: List[Dict[str, Any]] = field(default_factory=list)
    bench_players: List[Dict[str, Any]] = field(default_factory=list)
    inactive_players: List[Dict[str, Any]] = field(default_factory=list)
    last_updated: datetime = field(default_factory=datetime.now)
    source: str = "official"


@dataclass
class InjuryImpact:
    """Analysis of injury impact on team performance."""
    player_id: str
    player_name: str
    team_id: str
    injury_type: str
    impact_level: str  # "low", "medium", "high", "critical"
    minutes_impact: float  # Expected minutes reduction
    usage_impact: float  # Expected usage rate change
    team_rating_impact: float  # Expected team rating change
    prop_impact: Dict[str, float] = field(default_factory=dict)  # Impact on various props
    replacement_analysis: Dict[str, Any] = field(default_factory=dict)


class InjuryMonitor:
    """Monitor injuries and lineup changes across the league."""
    
    def __init__(self):
        self.injury_reports = {}
        self.lineup_data = {}
        self.impact_analysis = {}
        self.last_update = {}
        self.update_interval = 300  # 5 minutes
        
        # Injury severity mapping
        self.injury_severity = {
            "probable": 0.1,
            "questionable": 0.3,
            "doubtful": 0.7,
            "out": 1.0
        }
        
        # Position impact weights
        self.position_weights = {
            "PG": {"usage": 0.8, "minutes": 0.9, "team_rating": 0.6},
            "SG": {"usage": 0.7, "minutes": 0.8, "team_rating": 0.5},
            "SF": {"usage": 0.6, "minutes": 0.7, "team_rating": 0.4},
            "PF": {"usage": 0.5, "minutes": 0.6, "team_rating": 0.3},
            "C": {"usage": 0.4, "minutes": 0.5, "team_rating": 0.2}
        }
    
    def fetch_nba_injuries(self) -> List[InjuryReport]:
        """Fetch current NBA injury reports."""
        injuries = []
        
        try:
            # ESPN API for injury reports
            url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/news"
            params = {
                'limit': 50,
                'type': 'injury'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                injuries.extend(self._parse_espn_injuries(data))
            
            # Add delay to respect rate limits
            time.sleep(1)
            
        except Exception as e:
            print(f"Error fetching NBA injuries: {e}")
        
        return injuries
    
    def _parse_espn_injuries(self, data: Dict) -> List[InjuryReport]:
        """Parse ESPN injury data."""
        injuries = []
        
        if 'articles' not in data:
            return injuries
        
        for article in data['articles']:
            if 'injury' not in article.get('categories', []):
                continue
            
            # Extract injury information from article
            title = article.get('headline', '')
            content = article.get('description', '')
            
            # Parse player and injury details
            injury_info = self._extract_injury_info(title, content)
            if injury_info:
                injuries.append(injury_info)
        
        return injuries
    
    def _extract_injury_info(self, title: str, content: str) -> Optional[InjuryReport]:
        """Extract injury information from text."""
        # This is a simplified parser - in production, you'd use more sophisticated NLP
        # Look for player names and injury status
        
        # Common injury status patterns
        status_patterns = {
            "probable": r"probable|likely to play|expected to play",
            "questionable": r"questionable|game-time decision|GTD",
            "doubtful": r"doubtful|unlikely to play",
            "out": r"out|will not play|ruled out|sidelined"
        }
        
        # Extract status
        injury_status = "active"
        for status, pattern in status_patterns.items():
            if re.search(pattern, title + " " + content, re.IGNORECASE):
                injury_status = status
                break
        
        # Extract player name (simplified)
        # In production, you'd use a more sophisticated name extraction
        player_name = self._extract_player_name(title)
        
        if not player_name or injury_status == "active":
            return None
        
        # Create injury report
        return InjuryReport(
            player_id="",  # Would need to lookup from player database
            player_name=player_name,
            team_id="",  # Would need to lookup from team database
            injury_status=injury_status,
            injury_description=content[:200] + "..." if len(content) > 200 else content,
            last_updated=datetime.now(),
            source="espn"
        )
    
    def _extract_player_name(self, text: str) -> Optional[str]:
        """Extract player name from text (simplified)."""
        # This is a very basic implementation
        # In production, you'd use a comprehensive player name database
        
        # Common NBA player name patterns
        name_patterns = [
            r"([A-Z][a-z]+ [A-Z][a-z]+)",  # First Last
            r"([A-Z][a-z]+ [A-Z]\. [A-Z][a-z]+)",  # First M. Last
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return None
    
    def fetch_team_lineups(self, game_id: str) -> Optional[LineupInfo]:
        """Fetch starting lineup for a specific game."""
        try:
            # ESPN API for game lineups
            url = f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
            params = {'dates': datetime.now().strftime('%Y%m%d')}
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_lineup_data(data, game_id)
            
        except Exception as e:
            print(f"Error fetching lineup for game {game_id}: {e}")
        
        return None
    
    def _parse_lineup_data(self, data: Dict, game_id: str) -> Optional[LineupInfo]:
        """Parse lineup data from ESPN API."""
        if 'events' not in data:
            return None
        
        for event in data['events']:
            if event.get('id') == game_id:
                # Extract lineup information
                # This is simplified - ESPN API structure may vary
                lineup_info = LineupInfo(
                    team_id="",
                    team_name="",
                    game_id=game_id,
                    game_date=datetime.now()
                )
                
                return lineup_info
        
        return None
    
    def analyze_injury_impact(self, injury: InjuryReport, 
                            player_usage: PlayerUsage,
                            team_rating: TeamRating) -> InjuryImpact:
        """Analyze the impact of an injury on team performance."""
        
        # Get injury severity
        severity_factor = self.injury_severity.get(injury.injury_status, 0.0)
        
        # Calculate impact based on player position and usage
        position = player_usage.position
        position_weight = self.position_weights.get(position, {"usage": 0.5, "minutes": 0.5, "team_rating": 0.3})
        
        # Calculate impacts
        minutes_impact = player_usage.minutes_per_game * severity_factor * position_weight["minutes"]
        usage_impact = player_usage.usage_rate * severity_factor * position_weight["usage"]
        team_rating_impact = team_rating.power_rating * severity_factor * position_weight["team_rating"] * 0.1
        
        # Determine impact level
        if severity_factor >= 0.8:
            impact_level = "critical"
        elif severity_factor >= 0.5:
            impact_level = "high"
        elif severity_factor >= 0.3:
            impact_level = "medium"
        else:
            impact_level = "low"
        
        # Calculate prop impacts
        prop_impact = {
            "points": player_usage.points_per_game * severity_factor * 0.8,
            "rebounds": player_usage.rebounds_per_game * severity_factor * 0.6,
            "assists": player_usage.assists_per_game * severity_factor * 0.7,
            "minutes": minutes_impact
        }
        
        # Analyze replacement options
        replacement_analysis = self._analyze_replacement_options(injury, player_usage)
        
        return InjuryImpact(
            player_id=injury.player_id,
            player_name=injury.player_name,
            team_id=injury.team_id,
            injury_type=injury.injury_description,
            impact_level=impact_level,
            minutes_impact=minutes_impact,
            usage_impact=usage_impact,
            team_rating_impact=team_rating_impact,
            prop_impact=prop_impact,
            replacement_analysis=replacement_analysis
        )
    
    def _analyze_replacement_options(self, injury: InjuryReport, 
                                   player_usage: PlayerUsage) -> Dict[str, Any]:
        """Analyze potential replacement players."""
        # This would integrate with team roster data
        # For now, return basic analysis
        
        return {
            "backup_available": True,
            "backup_quality": "average",
            "expected_minutes_redistribution": {
                "backup_player": player_usage.minutes_per_game * 0.6,
                "other_players": player_usage.minutes_per_game * 0.4
            },
            "usage_redistribution": {
                "backup_player": player_usage.usage_rate * 0.5,
                "other_players": player_usage.usage_rate * 0.5
            }
        }
    
    def update_injury_database(self):
        """Update the injury database with latest information."""
        current_time = datetime.now()
        
        # Check if update is needed
        if (current_time - self.last_update.get('injuries', datetime.min)).seconds < self.update_interval:
            return
        
        # Fetch new injury reports
        new_injuries = self.fetch_nba_injuries()
        
        # Update injury database
        for injury in new_injuries:
            key = f"{injury.team_id}_{injury.player_id}"
            self.injury_reports[key] = injury
        
        self.last_update['injuries'] = current_time
        
        print(f"Updated injury database with {len(new_injuries)} new reports")
    
    def get_team_injuries(self, team_id: str) -> List[InjuryReport]:
        """Get all injuries for a specific team."""
        team_injuries = []
        
        for key, injury in self.injury_reports.items():
            if injury.team_id == team_id:
                team_injuries.append(injury)
        
        return team_injuries
    
    def get_player_injury_status(self, player_id: str) -> Optional[InjuryReport]:
        """Get injury status for a specific player."""
        for injury in self.injury_reports.values():
            if injury.player_id == player_id:
                return injury
        
        return None
    
    def get_high_impact_injuries(self) -> List[InjuryImpact]:
        """Get list of high-impact injuries."""
        high_impact = []
        
        for impact in self.impact_analysis.values():
            if impact.impact_level in ["high", "critical"]:
                high_impact.append(impact)
        
        return high_impact


class LineupAnalyzer:
    """Analyze lineup changes and their betting implications."""
    
    def __init__(self):
        self.lineup_history = {}
        self.rotation_patterns = {}
    
    def analyze_lineup_change(self, old_lineup: LineupInfo, 
                            new_lineup: LineupInfo) -> Dict[str, Any]:
        """Analyze the impact of lineup changes."""
        
        changes = {
            "lineup_changes": [],
            "rotation_changes": [],
            "impact_analysis": {},
            "betting_implications": []
        }
        
        # Compare starting lineups
        old_starters = {p["player_id"] for p in old_lineup.starting_lineup}
        new_starters = {p["player_id"] for p in new_lineup.starting_lineup}
        
        # Find changes
        added_starters = new_starters - old_starters
        removed_starters = old_starters - new_starters
        
        for player_id in added_starters:
            changes["lineup_changes"].append({
                "type": "added_to_starting",
                "player_id": player_id,
                "impact": "positive"
            })
        
        for player_id in removed_starters:
            changes["lineup_changes"].append({
                "type": "removed_from_starting",
                "player_id": player_id,
                "impact": "negative"
            })
        
        # Analyze betting implications
        changes["betting_implications"] = self._analyze_betting_implications(changes)
        
        return changes
    
    def _analyze_betting_implications(self, changes: Dict) -> List[str]:
        """Analyze betting implications of lineup changes."""
        implications = []
        
        for change in changes["lineup_changes"]:
            if change["type"] == "added_to_starting":
                implications.append(f"Player {change['player_id']} added to starting lineup - consider OVER props")
            elif change["type"] == "removed_from_starting":
                implications.append(f"Player {change['player_id']} removed from starting lineup - consider UNDER props")
        
        return implications


class InjuryAlertSystem:
    """Alert system for significant injury updates."""
    
    def __init__(self):
        self.alert_thresholds = {
            "critical_injury": 0.8,
            "high_impact_injury": 0.5,
            "lineup_change": 0.3
        }
        self.subscribers = []
        self.alert_history = []
    
    def add_subscriber(self, callback_function):
        """Add a subscriber to injury alerts."""
        self.subscribers.append(callback_function)
    
    def check_for_alerts(self, injury_impact: InjuryImpact):
        """Check if injury impact warrants an alert."""
        
        if injury_impact.impact_level == "critical":
            self._send_alert("critical_injury", injury_impact)
        elif injury_impact.impact_level == "high":
            self._send_alert("high_impact_injury", injury_impact)
    
    def _send_alert(self, alert_type: str, data: Any):
        """Send alert to all subscribers."""
        alert = {
            "type": alert_type,
            "timestamp": datetime.now(),
            "data": data
        }
        
        self.alert_history.append(alert)
        
        # Notify subscribers
        for subscriber in self.subscribers:
            try:
                subscriber(alert)
            except Exception as e:
                print(f"Error sending alert to subscriber: {e}")
    
    def get_recent_alerts(self, hours: int = 24) -> List[Dict]:
        """Get recent alerts within specified hours."""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        return [
            alert for alert in self.alert_history
            if alert["timestamp"] > cutoff_time
        ]


class InjuryDataExporter:
    """Export injury data for analysis and reporting."""
    
    def __init__(self):
        self.export_formats = ["json", "csv", "excel"]
    
    def export_injury_report(self, injuries: List[InjuryReport], 
                           format_type: str = "json") -> str:
        """Export injury report in specified format."""
        
        if format_type == "json":
            return self._export_json(injuries)
        elif format_type == "csv":
            return self._export_csv(injuries)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
    
    def _export_json(self, injuries: List[InjuryReport]) -> str:
        """Export injuries as JSON."""
        data = []
        
        for injury in injuries:
            data.append({
                "player_id": injury.player_id,
                "player_name": injury.player_name,
                "team_id": injury.team_id,
                "injury_status": injury.injury_status,
                "injury_description": injury.injury_description,
                "minutes_limit": injury.minutes_limit,
                "expected_return": injury.expected_return.isoformat() if injury.expected_return else None,
                "last_updated": injury.last_updated.isoformat(),
                "source": injury.source
            })
        
        return json.dumps(data, indent=2)
    
    def _export_csv(self, injuries: List[InjuryReport]) -> str:
        """Export injuries as CSV."""
        csv_lines = ["player_id,player_name,team_id,injury_status,injury_description,minutes_limit,expected_return,last_updated,source"]
        
        for injury in injuries:
            expected_return = injury.expected_return.isoformat() if injury.expected_return else ""
            csv_lines.append(f"{injury.player_id},{injury.player_name},{injury.team_id},{injury.injury_status},{injury.injury_description},{injury.minutes_limit},{expected_return},{injury.last_updated.isoformat()},{injury.source}")
        
        return "\n".join(csv_lines)


# Example usage
if __name__ == "__main__":
    # Create components
    injury_monitor = InjuryMonitor()
    lineup_analyzer = LineupAnalyzer()
    alert_system = InjuryAlertSystem()
    data_exporter = InjuryDataExporter()
    
    # Set up alert subscriber
    def handle_injury_alert(alert):
        print(f"INJURY ALERT: {alert['type']} - {alert['data'].player_name}")
    
    alert_system.add_subscriber(handle_injury_alert)
    
    # Update injury database
    print("Updating injury database...")
    injury_monitor.update_injury_database()
    
    # Get team injuries
    team_injuries = injury_monitor.get_team_injuries("1610612744")  # Warriors
    print(f"Found {len(team_injuries)} injuries for Warriors")
    
    for injury in team_injuries:
        print(f"  {injury.player_name}: {injury.injury_status} - {injury.injury_description}")
    
    # Analyze injury impact (example)
    if team_injuries:
        example_injury = team_injuries[0]
        
        # Create example player usage and team rating
        player_usage = PlayerUsage(
            player_id=example_injury.player_id,
            player_name=example_injury.player_name,
            team_id=example_injury.team_id,
            position="PG",
            usage_rate=25.0,
            minutes_per_game=32.0,
            points_per_game=18.5,
            rebounds_per_game=4.2,
            assists_per_game=7.8,
            field_goal_pct=45.2,
            three_point_pct=38.1
        )
        
        team_rating = TeamRating(
            team_id=example_injury.team_id,
            team_name="Golden State Warriors",
            elo_rating=1600.0,
            power_rating=110.5,
            offensive_rating=115.2,
            defensive_rating=108.7,
            pace=102.3,
            last_updated=datetime.now(),
            season="2024-25"
        )
        
        # Analyze impact
        impact = injury_monitor.analyze_injury_impact(example_injury, player_usage, team_rating)
        
        print(f"\nInjury Impact Analysis for {impact.player_name}:")
        print(f"  Impact Level: {impact.impact_level}")
        print(f"  Minutes Impact: {impact.minutes_impact:.1f}")
        print(f"  Usage Impact: {impact.usage_impact:.1f}")
        print(f"  Team Rating Impact: {impact.team_rating_impact:.1f}")
        print(f"  Prop Impacts: {impact.prop_impact}")
        
        # Check for alerts
        alert_system.check_for_alerts(impact)
    
    # Export injury data
    if team_injuries:
        json_export = data_exporter.export_injury_report(team_injuries, "json")
        print(f"\nExported {len(team_injuries)} injuries to JSON format")
        
        # Save to file
        with open("warriors_injuries.json", "w") as f:
            f.write(json_export)

import requests
from datetime import datetime
import json
import time

# Import functions from the main script
import sys
sys.path.append('.')

from get_nba_schedule_with_stats import (
    get_nba_schedule,
    get_game_matchup_stats,
    display_matchup_stats
)

print("Testing with ONE game...")
print("=" * 100)

# Get schedule
games = get_nba_schedule(days=7)

if games:
    print(f"\nFound {len(games)} games. Testing with the first one...\n")
    
    # Process just the first game
    game = games[0]
    matchup_data = get_game_matchup_stats(game)
    display_matchup_stats(matchup_data)
    
    print("\n" + "=" * 100)
    print("Test complete!")
else:
    print("No games found!")



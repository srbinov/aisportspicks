import requests
from datetime import datetime, timedelta
import json

def get_nba_schedule(days=7):
    """
    Fetch NBA game schedules for the next specified number of days.
    Uses NBA.com's public API endpoints.
    """
    print(f"Fetching NBA schedule for the next {days} days...\n")
    
    # NBA Stats API endpoint for schedule
    # This endpoint provides game data by date
    base_url = "https://cdn.nba.com/static/json/liveData/scoreboard/todaysScoreboard_00.json"
    
    # Alternative endpoint that works better for schedules
    schedule_url = "https://stats.nba.com/stats/scheduleleaguev2"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'application/json',
        'Referer': 'https://www.nba.com/',
        'x-nba-stats-origin': 'stats',
        'x-nba-stats-token': 'true'
    }
    
    games = []
    
    # Get dates for the next 7 days
    for day_offset in range(days):
        target_date = datetime.now() + timedelta(days=day_offset)
        date_str = target_date.strftime('%Y-%m-%d')
        
        # Using the scoreboard endpoint for each day
        url = f"https://cdn.nba.com/static/json/liveData/scoreboard/todaysScoreboard_00.json"
        
        # Try the alternative approach - using data.nba.com endpoint
        date_param = target_date.strftime('%m/%d/%Y')
        schedule_endpoint = f"https://data.nba.com/data/10s/v2015/json/mobile_teams/nba/2024/league/00_full_schedule.json"
        
        try:
            # Using ESPN's public API (no key required)
            espn_url = f"http://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
            params = {
                'dates': target_date.strftime('%Y%m%d')
            }
            
            response = requests.get(espn_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'events' in data and len(data['events']) > 0:
                    for event in data['events']:
                        game_info = {
                            'date': date_str,
                            'time': event.get('date', ''),
                            'status': event.get('status', {}).get('type', {}).get('description', 'Scheduled'),
                            'home_team': event['competitions'][0]['competitors'][0]['team']['displayName'],
                            'away_team': event['competitions'][0]['competitors'][1]['team']['displayName'],
                            'venue': event['competitions'][0].get('venue', {}).get('fullName', 'N/A')
                        }
                        games.append(game_info)
                else:
                    # No games on this day
                    pass
            else:
                print(f"Error fetching data for {date_str}: Status {response.status_code}")
                
        except Exception as e:
            print(f"Error fetching schedule for {date_str}: {str(e)}")
            continue
    
    return games

def display_schedule(games):
    """Display the schedule in a readable format."""
    if not games:
        print("No games scheduled for the next 7 days.")
        return
    
    print("=" * 80)
    print(f"NBA SCHEDULE - NEXT 7 DAYS")
    print("=" * 80)
    
    current_date = None
    for game in games:
        game_date = game['date']
        
        # Print date header when date changes
        if game_date != current_date:
            current_date = game_date
            date_obj = datetime.strptime(game_date, '%Y-%m-%d')
            print(f"\n{date_obj.strftime('%A, %B %d, %Y')}")
            print("-" * 80)
        
        # Convert game time to readable format
        try:
            game_time = datetime.strptime(game['time'], '%Y-%m-%dT%H:%MZ')
            time_str = game_time.strftime('%I:%M %p ET')
        except:
            time_str = 'TBD'
        
        print(f"  {game['away_team']} @ {game['home_team']}")
        print(f"     Time: {time_str} | {game['status']}")
        if game.get('venue'):
            print(f"     Venue: {game['venue']}")
        print()
    
    print("=" * 80)
    print(f"Total games: {len(games)}")

def save_to_json(games, filename='nba_schedule.json'):
    """Save the schedule to a JSON file."""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(games, f, indent=2, ensure_ascii=False)
    print(f"\nSchedule saved to {filename}")

if __name__ == "__main__":
    # Fetch schedule for next 7 days
    games = get_nba_schedule(days=7)
    
    # Display the schedule
    display_schedule(games)
    
    # Save to JSON file
    if games:
        save_to_json(games)


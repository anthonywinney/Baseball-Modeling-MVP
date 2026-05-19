import statsapi
import pandas as pd
import random

def get_team_errors_and_inning(gamePk, timecode):
    params = {
        "gamePk": gamePk,
        "fields": "gameData,teams,teamName,shortName,status,abstractGameState,liveData,linescore,innings,num,home,away,runs,hits,errors,currentInning,inningState",
        "timecode": timecode
    }
    r = statsapi.get("game", params=params)

    away_errors = r["liveData"]["linescore"].get("teams", {}).get("away", {}).get("errors", 0)
    home_errors = r["liveData"]["linescore"].get("teams", {}).get("home", {}).get("errors", 0)

    inning = int(r["liveData"]["linescore"].get("currentInning", "1"))
    top_or_bottom = r["liveData"]["linescore"].get("inningState", "Top")

    if top_or_bottom == "Top":
        top_or_bottom = 0
    else:
        top_or_bottom = 1

    #print("inning: " + str(inning) + " top_or_bottom: " + str(top_or_bottom))
    
    return int(away_errors), int(home_errors), inning, top_or_bottom

def get_avg_batting_avg(snapshot):
        
    away_avg_batting_avg = 0.0
    away_batters = snapshot["awayBatters"]
    away_batters.pop(0)
    for batter in away_batters:
        away_avg_batting_avg += float(batter["avg"]) if float(batter["avg"]) != 0 else 0.2
    away_avg_batting_avg /= len(away_batters)

    home_avg_batting_avg = 0.0
    home_batters = snapshot["homeBatters"]
    home_batters.pop(0)
    for batter in home_batters:
        home_avg_batting_avg += float(batter["avg"]) if float(batter["avg"]) != 0 else 0.2
    home_avg_batting_avg /= len(home_batters)

    return float(away_avg_batting_avg), float(home_avg_batting_avg)

def get_current_pitcher_era(snapshot):
    
    away_current_pitcher_era = snapshot["awayPitchers"][len(snapshot["awayPitchers"]) - 1]["era"]
    if away_current_pitcher_era == '-.--' or '0.0':
        away_current_pitcher_era = 3.5

    home_current_pitcher_era = snapshot["homePitchers"][len(snapshot["homePitchers"]) - 1]["era"]
    if home_current_pitcher_era == '-.--' or '0.0':
        home_current_pitcher_era = 3.5

    return float(away_current_pitcher_era), float(home_current_pitcher_era)

# Number of snapshots per game
num_timestamps_per_game = 1

# Get all the completed games from 3/28/25 - 4/7/25 (skipping Tokyo series and first day of season)
games = statsapi.schedule(start_date='03/28/2025', end_date='04/07/2025')
completed_games = [game['game_id'] for game in games if game['status'] == 'Final']

# Define the columns for your training data
columns = [
    'home_runs', 'away_runs',
    'home_hits', 'away_hits',
    'home_errors', 'away_errors',
    'home_total_pitches', 'away_total_pitches',
    # 'home_wins', 'home_losses', -- still need to figure this out
    # 'away_wins', 'away_losses', -- still need to figure this out
    'home_avg_batting_avg', 'away_avg_batting_avg',
    # 'home_current_pitcher_era', 'away_current_pitcher_era', -- still need to figure this out
    'inning', 'top_or_bottom',
    'winner'  # target: 0 for away win, 1 for home win
]

# Initialize the data rows
data_rows = []
print(len(completed_games))
progressCheck = 0

for game_id_index, game_id in enumerate(completed_games):

    if progressCheck % 20 == 0:
        print(str(float(game_id_index/len(completed_games))) + " done")

    all_timestamps = statsapi.get('game_timestamps', {'gamePk': game_id})
    timestamps = random.sample(all_timestamps, num_timestamps_per_game)

    game = statsapi.boxscore_data(game_id)
    winner = 1 if int(game["awayBattingTotals"]["r"]) < int(game["homeBattingTotals"]["r"]) else 0

    for timestamp in timestamps:
        snapshot = statsapi.boxscore_data(game_id, timecode=timestamp)

        away_runs = int(snapshot["awayBattingTotals"]["r"])
        home_runs = int(snapshot["homeBattingTotals"]["r"])
        away_hits = int(snapshot["awayBattingTotals"]["h"])    
        home_hits = int(snapshot["homeBattingTotals"]["h"])
        away_errors, home_errors, inning, top_or_bottom = get_team_errors_and_inning(game_id, timestamp)
        away_total_pitches = int(snapshot["away"]["teamStats"]["pitching"]["numberOfPitches"])
        home_total_pitches = int(snapshot["home"]["teamStats"]["pitching"]["numberOfPitches"])
        # away_wins = ??? -- figure out how to get this data later 
        # home_wins = ???
        away_avg_batting_avg, home_avg_batting_avg = get_avg_batting_avg(snapshot)
        away_current_pitcher_era, home_current_pitcher_era = get_current_pitcher_era(snapshot)
    for timestamp in timestamps:
        snapshot = statsapi.boxscore_data(game_id, timecode=timestamp)

        away_runs = int(snapshot["awayBattingTotals"]["r"])
        home_runs = int(snapshot["homeBattingTotals"]["r"])
        away_hits = int(snapshot["awayBattingTotals"]["h"])    
        home_hits = int(snapshot["homeBattingTotals"]["h"])
        away_errors, home_errors, inning, top_or_bottom = get_team_errors_and_inning(game_id, timestamp)
        away_total_pitches = int(snapshot["away"]["teamStats"]["pitching"]["numberOfPitches"])
        home_total_pitches = int(snapshot["home"]["teamStats"]["pitching"]["numberOfPitches"])
        # away_wins = ??? -- figure out how to get this data later 
        # home_wins = ???
        away_avg_batting_avg, home_avg_batting_avg = get_avg_batting_avg(snapshot)
        # away_current_pitcher_era, home_current_pitcher_era = get_current_pitcher_era(snapshot) -- all giving default values, figure it out later


        row = {
            'home_runs': home_runs, 
            'away_runs': away_runs,
            'home_hits': home_hits,
            'away_hits': away_hits,
            'home_errors': home_errors,
            'away_errors': away_errors,
            'home_total_pitches': home_total_pitches,
            'away_total_pitches': away_total_pitches,
            # 'home_wins': home_wins,  # Replace with the actual logic for wins
            # 'away_wins': away_wins,  # Replace with the actual logic for wins
            'home_avg_batting_avg': home_avg_batting_avg,
            'away_avg_batting_avg': away_avg_batting_avg,
            # 'home_current_pitcher_era': home_current_pitcher_era,
            # 'away_current_pitcher_era': away_current_pitcher_era,
            'inning': inning,
            'top_or_bottom': top_or_bottom,
            'winner': winner  # 0 for away win, 1 for home win
        }

        data_rows.append(row)

        # print("away_runs: " + str(away_runs) + " home_runs: " + str(home_runs))
        # print("away_hits: " + str(away_hits) + " home_hits: " + str(home_hits))
        # print("away_errors: " + str(away_errors) + " home_errors: " + str(home_errors))
        # print("away_total_pitches: " + str(away_total_pitches) + " home_total_pitches: " + str(home_total_pitches))
        # print("away_avg_batting_avg: " + str(away_avg_batting_avg) + " home_avg_batting_avg: " + str(home_avg_batting_avg))
        # print("away_current_pitcher_era: " + str(away_current_pitcher_era) + " home_current_pitcher_era: " + str(home_current_pitcher_era))
        # print("inning: " + str(inning) + " top_or_bottom: " + str(top_or_bottom))
        # print("winner: " + str(winner))
        # print("game_id " + str(game_id) + " timestamp " + str(timestamp) + " good")


training_data = pd.DataFrame(data_rows, columns=columns)
training_data.to_csv("initial_training_data.csv", index=False)
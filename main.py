import statsapi
from datetime import datetime, timedelta
import pytz
import tkinter as tk
import threading
import time
import joblib
import pandas as pd

model = joblib.load("logistic_regression_model.joblib")

def predict(gamePk):

    snapshot = statsapi.boxscore_data(gamePk)

    away_runs = int(snapshot["awayBattingTotals"]["r"])
    home_runs = int(snapshot["homeBattingTotals"]["r"])
    away_hits = int(snapshot["awayBattingTotals"]["h"])    
    home_hits = int(snapshot["homeBattingTotals"]["h"])

    params = {
        "gamePk": gamePk,
        "fields": "gameData,teams,teamName,shortName,status,abstractGameState,liveData,linescore,innings,num,home,away,runs,hits,errors,currentInning,inningState",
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
    
    away_total_pitches = int(snapshot["away"]["teamStats"]["pitching"]["numberOfPitches"])
    home_total_pitches = int(snapshot["home"]["teamStats"]["pitching"]["numberOfPitches"])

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
    
    print("away_runs: " + str(away_runs) + " home_runs: " + str(home_runs))
    print("away_hits: " + str(away_hits) + " home_hits: " + str(home_hits))
    print("away_errors: " + str(away_errors) + " home_errors: " + str(home_errors))
    print("away_total_pitches: " + str(away_total_pitches) + " home_total_pitches: " + str(home_total_pitches))
    print("away_avg_batting_avg: " + str(away_avg_batting_avg) + " home_avg_batting_avg: " + str(home_avg_batting_avg))
    print("inning: " + str(inning) + " top_or_bottom: " + str(top_or_bottom))

    game_data = {
        'home_runs': home_runs,
        'away_runs': away_runs,
        'home_hits': home_hits,
        'away_hits': away_hits,
        'home_errors': home_errors,
        'away_errors': away_errors,
        'home_total_pitches': home_total_pitches,
        'away_total_pitches': away_total_pitches,
        'home_avg_batting_avg': home_avg_batting_avg,
        'away_avg_batting_avg': away_avg_batting_avg,
        'inning': inning,
        'top_or_bottom': top_or_bottom  # 1 for top of the inning, 0 for bottom
    }

    print("\n" + make_prediction(game_data))

def make_prediction(game_data):
    df = pd.DataFrame([game_data])
    probabilities = model.predict_proba(df)
    probability_home_win = probabilities[:, 1]
    return "The home team is expected to win with probability " + str(probability_home_win)

def format_game_datetime_pacific(game_datetime):
    # Step 1: Parse the game_datetime string into a datetime object (UTC time)
    game_datetime_utc = datetime.strptime(game_datetime, '%Y-%m-%dT%H:%M:%SZ')

    # Step 2: Convert the UTC time to Pacific Time
    pacific_tz = pytz.timezone('US/Pacific')
    game_datetime_pacific = game_datetime_utc.replace(tzinfo=pytz.utc).astimezone(pacific_tz)

    # Step 3: Format the game_datetime in 'mm/dd/yyyy at xx:xx [am/pm] PT' format
    formatted_game_datetime = game_datetime_pacific.strftime('%I:%M %p PT')

    return formatted_game_datetime    

def print_todays_games():
    # Get today's date in 'yyyy-mm-dd' format
    today_pacific = datetime.now(pytz.timezone('US/Pacific')).strftime('%m/%d/%Y')
    # Fetch the games for today
    games = statsapi.schedule(date=today_pacific)

    # Define categories for the games
    current_games = {}
    upcoming_games = {}
    finished_games = {}

    # Loop through the games and categorize them based on game status
    for game in games:
        game_status = game.get('status', '')
        home_team = game.get('home_name', '')
        away_team = game.get('away_name', '')
        home_score = game.get('home_score', 0)
        away_score = game.get('away_score', 0)
        game_datetime = game.get('game_datetime', '')
        game_datetime_pacific = format_game_datetime_pacific(game_datetime)
        game_id = game.get('game_id', '')
        print(home_team + " " + str(game_id))
        
        # Prepare the game summary
        game_summary = f"{away_team} @ {home_team}"

        # Current Games (In Progress)
        if game_status == 'In Progress':
            inning_state = game.get('inning_state', '')
            current_inning = game.get('current_inning', '')
            game_summary = f"{game_summary} -- {inning_state} {current_inning} -- Score: {away_score}-{home_score}"
            current_games[game_summary] = game_id

        # Finished Games (Final)
        elif game_status == 'Final':
            winning_team = game.get('winning_team', '')
            losing_team = game.get('losing_team', '')
            game_summary = f"{game_summary} -- Final: {away_score}-{home_score} -- {winning_team} wins"
            finished_games[game_summary] = game_id

        # Upcoming Games (else)
        else:
            game_summary = f"{game_summary} -- Scheduled at {game_datetime_pacific}"
            upcoming_games[game_summary] = game_id

        
    game_counter = 0
    game_counter_to_game_id = {}

    # Print the results
    print("Schedule for " + today_pacific)
    print("------------------")
    print("\nCurrent Games:")
    if current_games:
        for game_summary, game_id in current_games.items():
            print(f"[{game_counter}] {game_summary}")
            game_counter_to_game_id[game_counter] = current_games[game_summary]

            game_counter += 1
            
    else:
        print("No current games in progress.")

    print("\nUpcoming Games:")
    if upcoming_games:
        for game_summary, game_id in upcoming_games.items():
            print(f"[{game_counter}] {game_summary}")
            game_counter_to_game_id[game_counter] = upcoming_games[game_summary]

            game_counter += 1
    else:
        print("No upcoming games scheduled.")

    print("\nFinished Games:")
    if finished_games:
        for game_summary, game_id in finished_games.items():
            print(f"[{game_counter}] {game_summary}")
            game_counter_to_game_id[game_counter] = finished_games[game_summary]

            game_counter += 1
    else:
        print("No finished games today.")

    try:
        game_number_input = int(input("\nEnter the game number to open the game's GUI: "))
        
        # Find the selected game in the appropriate category
        if game_number_input < 0 or game_number_input >= game_counter:
            print("Invalid game number.")
        else:
            # You can implement your own GUI launching logic here
            print(f"Opening GUI for game number {game_number_input}...")
            # Launch the GUI for the game (this is a placeholder for actual GUI code)
            # open_game_gui(game_counter_to_game_id[game_number_input])  # You can define this function based on your GUI implementation
            predict(game_counter_to_game_id[game_number_input])


    except ValueError:
        print("Please enter a valid number.")

def update_game_gui(text_widget, game_id):
    while True:
        data = statsapi.boxscore_data(gamePk=game_id)
        away_team = data["teamInfo"]["away"]["teamName"]
        home_team = data["teamInfo"]["home"]["teamName"]
        away_score = data["teamInfo"]["home"]["teamName"]
        home_score = data["liveData"]["boxscore"]["teams"]["home"]["score"]
        # Clear the previous content
        text_widget.delete(1.0, tk.END)

        if home_team:
            # Display the current game data in the text widget
            text_widget.insert(tk.END, f"Game: {away_team} @ {home_team}\n")
            text_widget.insert(tk.END, f"Score: {away_score}-{home_score}\n")
            
        # Scroll the text to the bottom
        text_widget.yview(tk.END)

        # Wait for 10 seconds before updating again
        time.sleep(10)

def open_game_gui(game_id):
    # Create the main window
    window = tk.Tk()
    window.title(f"Game GUI - Game {game_id}")
    window.geometry("600x400")

    # Create a scrollable text widget
    text_widget = tk.Text(window, wrap=tk.WORD, height=20, width=80)
    text_widget.pack(padx=10, pady=10)

    # Start the thread to update the game data every 10 seconds
    threading.Thread(target=update_game_gui, args=(text_widget, game_id), daemon=True).start()

    # Start the GUI main loop
    window.mainloop()


# Example usage:
print_todays_games()    

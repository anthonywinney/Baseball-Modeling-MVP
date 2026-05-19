This is the code repository for the Baseball Modeling MVP -- the goal is to make live predictions on the winner of baseball games, using the data that has accumulated so far in the specific game. Written April 2025.

## Files

### `build_training_data.py`
Python program to build the training data. Pulls random snapshots of games from the first few weeks of the 2025 season and writes to `initial_training_data.csv`.

### `initial_training_data.csv`
Data used to train the model. Included features:
home_runs	away_runs	home_hits	away_hits	home_errors	away_errors	home_total_pitches	away_total_pitches	home_avg_batting_avg	away_avg_batting_avg	inning	top_or_bottom	

Target variable: winner (1 for home, 0 for away)

### `model.py`
Logistic regression model with a 50% threshold built on the training data. Reserves 20% of the training data as the holdout set and evaluates model accuracy.

### `logistic_regression_model.joblib`
Saved model to be used in the main function.

### `main.py`
Main user-facing program. Prints the current live games and scheduled games for the day using mlb-stats-api. User can select a game in the terminal, and the program fetches the input variable values from the api and prints a prediction for home team win probability. 

### `\Facial Classification Testing`
Folder containing images of players and the main program to find correlation between emotion of player in image and team winning. Requires open source algorithm Deepface (not included) to classify images into emotion scores.

### `Baseball Modeling MVP Presentation.pdf`
Presentation of the MVP and its features.
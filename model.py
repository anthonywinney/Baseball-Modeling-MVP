import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
import joblib

# Load the data
df = pd.read_csv('initial_training_data.csv')

# Define the feature columns and target column
features = ['home_runs', 'away_runs', 'home_hits', 'away_hits', 'home_errors', 
            'away_errors', 'home_total_pitches', 'away_total_pitches', 
            'home_avg_batting_avg', 'away_avg_batting_avg', 'inning', 
            'top_or_bottom']
target = 'winner'

# Prepare the features and target
X = df[features]
y = df[target]

# Split the data into training and test sets (you can adjust the test size)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Initialize the logistic regression model
model = LogisticRegression()

# Train the model
model.fit(X_train, y_train)

# Evaluate the model (optional)
print(f"Model accuracy: {model.score(X_test, y_test) * 100:.2f}%")

# Save the trained model to a file
joblib.dump(model, 'logistic_regression_model.joblib')
print("Model saved to 'logistic_regression_model.joblib'")

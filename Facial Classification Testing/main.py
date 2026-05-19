import os
import pandas as pd
from deepface import DeepFace

# Path to your folder of images
image_folder = "C:/Users/Anthony/Desktop/Final Project/Facial Classification Testing/Dbacks 2025 win_loss photos"  # <-- change this to your folder path

# Initialize a list to hold our data
data = []

# Loop through each image
for filename in os.listdir(image_folder):
    if filename.endswith(('.jpg', '.jpeg', '.png', '.webp')):
        img_path = os.path.join(image_folder, filename)
        
        try:
            # Analyze the facial expression
            result = DeepFace.analyze(img_path=img_path, actions=['emotion'], enforce_detection=False)
            
            # Get dominant emotion scores
            emotions = result[0]['emotion']  # This is a dict of emotion scores
            
            # Get win/loss label from filename
            if 'win' in filename.lower():
                win = 1
            elif 'loss' in filename.lower():
                win = 0
            else:
                continue  # skip if filename doesn’t contain win/loss
            
            # Add emotion scores + win/loss to the data list
            row = {**emotions, 'win': win, 'filename': filename}
            data.append(row)
        
        except Exception as e:
            print(f"Skipping {filename} due to error: {e}")

# Convert to DataFrame
df = pd.DataFrame(data)

# Optional: save raw data to CSV
df.to_csv("emotion_vs_win.csv", index=False)

# Show correlations
correlations = df.corr(numeric_only=True)["win"].drop("win").sort_values(ascending=False)
print("Correlations with winning:")
print(correlations)

import matplotlib.pyplot as plt

correlations.plot(kind='bar', title='Emotion vs Win Correlation', color='skyblue')
plt.ylabel('Correlation with Winning')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
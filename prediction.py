import pandas as pd
from sklearn.ensemble import RandomForestClassifier

# Load dataset
data = pd.read_csv("diabetes_data.csv")

# Input columns
X = data[["Age", "Sugar", "BP"]]

# Output column
y = data["Risk"]

# Train model
model = RandomForestClassifier()

model.fit(X, y)

# Predict sample patient
prediction = model.predict([[45, 220, 150]])

if prediction[0] == 1:
    print("High Diabetes Risk")
else:
    print("Low Diabetes Risk")
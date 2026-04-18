import pandas as pd
import joblib
from sklearn.metrics import accuracy_score
import sys
import os

# Append current path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

from utils.preprocessing import load_and_preprocess

# Load model
model = joblib.load("models/flood_model.pkl")

# Preprocess
X_train, X_test, y_train, y_test, scaler, features = load_and_preprocess("datasets/flood.csv", models_dir="models")

# Predict
preds = model.predict(X_test)
acc = accuracy_score(y_test, preds)

print(f"Flood Accuracy: {acc*100:.2f}%")

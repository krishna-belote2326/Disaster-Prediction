import warnings
warnings.filterwarnings('ignore')
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
import numpy as np
import os

df = pd.read_csv('c:/Vs code/Disaster_Prediction/datasets/earthquake_data_tsunami.csv')
features = ['magnitude', 'cdi', 'mmi', 'sig', 'nst', 'dmin', 'gap', 'depth', 'latitude', 'longitude']
df = df.dropna(subset=features)
X = df[features].copy()
y = (df['magnitude'] >= 7.0).astype(int)

scaler = StandardScaler()
X_s = scaler.fit_transform(X)

model = LogisticRegression(random_state=42, class_weight='balanced')
model.fit(X_s, y)

def p(mag, cdi, mmi, sig, nst, dmin, gap, depth, lat, lon):
    return model.predict_proba(scaler.transform([[mag, cdi, mmi, sig, nst, dmin, gap, depth, lat, lon]]))[0][1]

with open('c:/Vs code/Disaster_Prediction/eq_lr_out.txt', 'w') as f:
    f.write(f"Moderate (5.5): {p(5.5, 5, 5, 450, 50, 5.0, 100, 50, 34, -118)}\n")
    f.write(f"High (7.4): {p(7.4, 8, 8, 1200, 150, 1.5, 45, 15, 35, -118)}\n")
    f.write(f"Low (4.0): {p(4.0, 2, 2, 150, 20, 10.0, 200, 100, 34, -118)}\n")
    f.write(f"V.High (9.0): {p(9.0, 10, 10, 2800, 350, 0.5, 20, 5, 38, 142)}\n")

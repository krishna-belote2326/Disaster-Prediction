import warnings
warnings.filterwarnings('ignore')
import pandas as pd
import numpy as np
import joblib

df = pd.read_csv('c:/Vs code/Disaster_Prediction/datasets/landslide_dataset.csv')
features = ['Rainfall_mm', 'Slope_Angle', 'Soil_Saturation', 'Vegetation_Cover',
            'Earthquake_Activity', 'Proximity_to_Water', 'Soil_Type_Gravel',
            'Soil_Type_Sand', 'Soil_Type_Silt']
model  = joblib.load('c:/Vs code/Disaster_Prediction/models/landslide_v2_model.pkl')
scaler = joblib.load('c:/Vs code/Disaster_Prediction/models/landslide_v2_scaler.pkl')
X = df[features].values
probs = model.predict_proba(scaler.transform(X))[:, 1]
df['prob'] = probs

print("Prob describe:")
print(df['prob'].describe().to_string())
print("\nUnique probs count:", df['prob'].nunique())
print("Sorted unique probs (first 20):", sorted(df['prob'].unique())[:20])
print("Sorted unique probs (last 20):", sorted(df['prob'].unique())[-20:])
print("\n--- Landslide=1 probs ---")
print(df[df['Landslide']==1]['prob'].describe().to_string())
print("\n--- Landslide=0 probs ---")
print(df[df['Landslide']==0]['prob'].describe().to_string())

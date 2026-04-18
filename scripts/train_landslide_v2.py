import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

os.makedirs('models', exist_ok=True)

def train_landslide_v2():
    print("\n" + "=" * 55)
    print("  TRAINING: Landslide Risk Model V2")
    print("=" * 55)
    df = pd.read_csv('datasets/landslide_dataset.csv')
    
    # Optional mapping if "Landslide" string needs conversion, but we saw it's already 1 or 0
    # Wait, in the output earlier it said Name: Landslide, dtype: int64
    target = 'Landslide' if 'Landslide' in df.columns else 'Landslide_Occurrence'
    
    features = [
        'Rainfall_mm', 'Slope_Angle', 'Soil_Saturation', 
        'Vegetation_Cover', 'Earthquake_Activity', 'Proximity_to_Water', 
        'Soil_Type_Gravel', 'Soil_Type_Sand', 'Soil_Type_Silt'
    ]
    df = df.dropna(subset=features + [target])
    
    X = df[features].copy()
    y = df[target].astype(int)

    print(f"  Dataset size: {len(X)} | Landslide Risk Target Balance: {y.sum()} / {len(y)}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s  = scaler.transform(X_test)

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        min_samples_split=4,
        min_samples_leaf=2,
        class_weight='balanced',
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train_s, y_train)
    preds = model.predict(X_test_s)
    acc = accuracy_score(y_test, preds)
    print(f"  Test Accuracy : {acc*100:.2f}%")
    print(classification_report(y_test, preds, target_names=['Safe', 'Landslide Risk']))

    joblib.dump(model,    'models/landslide_v2_model.pkl')
    joblib.dump(scaler,   'models/landslide_v2_scaler.pkl')
    joblib.dump(features, 'models/landslide_v2_features.pkl')
    print("  ✓ Landslide V2 model saved.\n")

if __name__ == '__main__':
    train_landslide_v2()

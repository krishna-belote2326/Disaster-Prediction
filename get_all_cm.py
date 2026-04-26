import os
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix
import warnings
warnings.filterwarnings('ignore')

MODELS_DIR = "models"
DATA_DIR = "datasets"

def main():
    print("Computing confusion matrices for all models using 80-20 split (random_state=42)...")
    
    # 1. Flood
    try:
        print("\n" + "="*50)
        print("FLOOD MODEL")
        print("="*50)
        df = pd.read_csv(os.path.join(DATA_DIR, 'flood.csv'))
        
        # In this dataset, we predict based on FloodProbability or we use a threshold?
        # Usually it's an R2 regression or if it's classification, > 0.5 threshold.
        # Let's check backend/app.py logic: it says ml_pred = int(model.predict(scaled)[0]). So it's classification.
        # If the target is continuous 'FloodProbability', we might have transformed it. 
        # Typically: df['FloodProbability'] = (df['FloodProbability'] > df['FloodProbability'].median()).astype(int) or > 0.5. Let's see the unique values.
        
        # It's better to just load what we can. Let's load the model and check if it's classifier.
        model = joblib.load(os.path.join(MODELS_DIR, "flood_model.pkl"))
        scaler = joblib.load(os.path.join(MODELS_DIR, "scaler.pkl"))
        features = joblib.load(os.path.join(MODELS_DIR, "feature_names.pkl"))
        
        # If 'FloodProbability' is continuous but prediction is binary, then it was trained on binarized data.
        target = 'FloodProbability'
        if df[target].nunique() > 2:
            df[target] = (df[target] > 0.5).astype(int)
            
        X = df[features]
        y = df[target]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        X_test_scaled = scaler.transform(X_test)
        preds = model.predict(X_test_scaled)
        # handle continuous output if it was regression
        if 'predict_proba' not in dir(model) and len(np.unique(preds)) > 2:
            preds = (preds > 0.5).astype(int)
            
        cm = confusion_matrix(y_test, preds)
        print("Confusion Matrix:")
        print(pd.DataFrame(cm, index=['Actual 0', 'Actual 1'], columns=['Predicted 0', 'Predicted 1']))
    except Exception as e:
        print(f"Error computing flood: {e}")

    # 2. Earthquake
    try:
        print("\n" + "="*50)
        print("EARTHQUAKE MODEL")
        print("="*50)
        df = pd.read_csv(os.path.join(DATA_DIR, 'database.csv'))
        model = joblib.load(os.path.join(MODELS_DIR, "earthquake_model.pkl"))
        scaler = joblib.load(os.path.join(MODELS_DIR, "earthquake_scaler.pkl"))
        features = joblib.load(os.path.join(MODELS_DIR, "earthquake_features.pkl"))
        
        target = 'Type'
        if target not in df.columns:
            # Maybe the target is derived
            df['High_Risk'] = (df['Magnitude'] >= 6.5).astype(int)
            target = 'High_Risk'
            
        # The out_acc_utf8.txt says "Dataset size: 782", meaning it's highly filtered or a different file
        # It's actually earthquake_data_tsunami.csv, not database.csv
        # Let's try earthquake_data_tsunami.csv
        df = pd.read_csv(os.path.join(DATA_DIR, 'earthquake_data_tsunami.csv'))
        # Usually it's 'tsunami' or 'type'
        target = 'tsunami'
        if 'Magnitude' in df.columns:
            target = 'High_Risk'
            df['High_Risk'] = (df['Magnitude'] >= 6.5).astype(int)
            
        X = df[features]
        y = df['High_Risk'] if 'High_Risk' in df.columns else df[target]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        preds = model.predict(scaler.transform(X_test))
        print("Confusion Matrix:")
        print(pd.DataFrame(confusion_matrix(y_test, preds), index=['Actual 0', 'Actual 1'], columns=['Predicted 0', 'Predicted 1']))
    except Exception as e:
        print(f"Error computing earthquake: {e}")

    # 3. Forest Fire
    try:
        print("\n" + "="*50)
        print("FOREST FIRE MODEL")
        print("="*50)
        df = pd.read_csv(os.path.join(DATA_DIR, 'forestfires.csv'))
        model = joblib.load(os.path.join(MODELS_DIR, "forestfire_model.pkl"))
        scaler = joblib.load(os.path.join(MODELS_DIR, "forestfire_scaler.pkl"))
        features = joblib.load(os.path.join(MODELS_DIR, "forestfire_features.pkl"))
        
        # target in forestfires.csv is 'area'
        df['Fire'] = (df['area'] > 0).astype(int)
        
        X = df[features]
        y = df['Fire']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        preds = model.predict(scaler.transform(X_test))
        print("Confusion Matrix:")
        print(pd.DataFrame(confusion_matrix(y_test, preds), index=['Actual 0', 'Actual 1'], columns=['Predicted 0', 'Predicted 1']))
    except Exception as e:
        print(f"Error computing forest fire: {e}")

    # 4. Landslide (V1)
    try:
        print("\n" + "="*50)
        print("LANDSLIDE (V1) MODEL")
        print("="*50)
        df = pd.read_csv(os.path.join(DATA_DIR, 'landslides.csv'))
        model = joblib.load(os.path.join(MODELS_DIR, "landslide_model.pkl"))
        scaler = joblib.load(os.path.join(MODELS_DIR, "landslide_scaler.pkl"))
        features = joblib.load(os.path.join(MODELS_DIR, "landslide_features.pkl"))
        
        # 'landslide' is not a column?
        if 'landslide_risk' in df.columns:
            target = 'landslide_risk'
        else:
            # if no target
            target = df.columns[-1]
            
        X = df[features]
        y = df[target]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        preds = model.predict(scaler.transform(X_test))
        print("Confusion Matrix:")
        print(pd.DataFrame(confusion_matrix(y_test, preds), index=['Actual 0', 'Actual 1'], columns=['Predicted 0', 'Predicted 1']))
    except Exception as e:
        print(f"Error computing landslide v1: {e}")

    # 5. Landslide V2
    try:
        print("\n" + "="*50)
        print("LANDSLIDE V2 MODEL")
        print("="*50)
        df = pd.read_csv(os.path.join(DATA_DIR, 'landslide_dataset.csv'))
        model = joblib.load(os.path.join(MODELS_DIR, "landslide_v2_model.pkl"))
        scaler = joblib.load(os.path.join(MODELS_DIR, "landslide_v2_scaler.pkl"))
        features = joblib.load(os.path.join(MODELS_DIR, "landslide_v2_features.pkl"))
        
        X = df[features]
        y = df['Landslide']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        preds = model.predict(scaler.transform(X_test))
        print("Confusion Matrix:")
        print(pd.DataFrame(confusion_matrix(y_test, preds), index=['Actual 0', 'Actual 1'], columns=['Predicted 0', 'Predicted 1']))
    except Exception as e:
        print(f"Error computing landslide v2: {e}")

    # 6. Tsunami
    try:
        print("\n" + "="*50)
        print("TSUNAMI MODEL")
        print("="*50)
        df = pd.read_csv(os.path.join(DATA_DIR, 'tsunami_dataset.csv'))
        model = joblib.load(os.path.join(MODELS_DIR, "tsunami_model.pkl"))
        scaler = joblib.load(os.path.join(MODELS_DIR, "tsunami_scaler.pkl"))
        features = joblib.load(os.path.join(MODELS_DIR, "tsunami_features.pkl"))
        
        # 'High Risk (M>=7.0)' in out_acc_utf8.txt
        df['High Risk'] = (df['EQ_MAGNITUDE'] >= 7.0).astype(int)
        
        X = df[features]
        y = df['High Risk']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        preds = model.predict(scaler.transform(X_test))
        print("Confusion Matrix:")
        print(pd.DataFrame(confusion_matrix(y_test, preds), index=['Actual 0', 'Actual 1'], columns=['Predicted 0', 'Predicted 1']))
    except Exception as e:
        print(f"Error computing tsunami: {e}")

    # 7. Forest Fire Image Detection
    try:
        print("\n" + "="*50)
        print("FOREST FIRE IMAGE MODEL")
        print("="*50)
        # We can just show the image confusion_matrix.png if possible, or read out_acc_utf8.txt which might have the accuracy. Wait, it's not saved easily in text. 
        # train_model.py trains it. It generates 'models/confusion_matrix.png'. Let's just output text that says it's stored in an image.
        print("Confusion matrix for the image model is saved as an image: models/confusion_matrix.png")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

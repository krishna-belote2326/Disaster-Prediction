import os
import sys
import numpy as np
import pandas as pd
import joblib

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))
os.chdir(os.path.join(os.path.dirname(__file__), "..", "backend"))
from app import models_store, load_all_models, _engineer_features, FEATURE_COLUMNS, _risk_label

load_all_models()

disasters = ['flood', 'earthquake', 'forestfire', 'landslide', 'tsunami']

# Min, Max, Type for each feature based on frontend
ranges = {
    'flood': {
        'CoastalVulnerability': (0, 16, int),
        'DamsQuality': (0, 16, int),
        'DeterioratingInfrastructure': (0, 16, int),
        'Watersheds': (0, 16, int),
        'Landslides': (0, 16, int)
    },
    'earthquake': {
        'magnitude': (0, 10, float),
        'cdi': (0, 10, int),
        'mmi': (0, 10, int),
        'sig': (0, 3000, int),
        'nst': (0, 500, int),
        'dmin': (0, 50, float),
        'gap': (0, 360, int),
        'depth': (0, 700, int),
        'latitude': (-90, 90, float),
        'longitude': (-180, 180, float)
    },
    'forestfire': {
        'FFMC': (18, 100, int),
        'DMC': (1, 300, int),
        'DC': (7, 860, int),
        'ISI': (0, 60, float),
        'temp': (2, 40, float),
        'RH': (15, 100, int),
        'wind': (0.4, 10, float),
        'rain': (0, 7, float)
    },
    'landslide': {
        'latitude': (-90, 90, float),
        'longitude': (-180, 180, float),
        'population': (0, 1000000, int),
        'distance': (0, 500, int)
    },
    'tsunami': {
        'LATITUDE': (-90, 90, float),
        'LONGITUDE': (-180, 180, float),
        'EQ_MAGNITUDE': (0, 10, float),
        'EQ_DEPTH': (0, 200, int)
    }
}

def generate_random_sample(disaster):
    sample = {}
    for f, (min_v, max_v, t) in ranges[disaster].items():
        if t == int:
            sample[f] = np.random.randint(min_v, max_v + 1)
        else:
            sample[f] = round(np.random.uniform(min_v, max_v), 2)
    return sample

def get_prob(disaster, sample):
    model = models_store[disaster]['model']
    scaler = models_store[disaster]['scaler']
    feature_names = models_store[disaster]['features']
    
    data = sample.copy()
    if disaster == "flood":
        if "DamsQuality" in data: data["DamsQuality"] = 16 - float(data["DamsQuality"])
        if "Watersheds" in data: data["Watersheds"] = 16 - float(data["Watersheds"])
        for c in FEATURE_COLUMNS:
            if c not in data: data[c] = 5
        df_input = pd.DataFrame([{c: data[c] for c in FEATURE_COLUMNS}])
        df_input = _engineer_features(df_input)
        df_input = df_input[feature_names]
        input_arr = df_input.values.astype(float)
    else:
        input_arr = np.array([float(data[c]) for c in feature_names]).reshape(1, -1)
        
    scaled = scaler.transform(input_arr)
    prob = float(model.predict_proba(scaled)[0][1])
    return prob

import json
output = {}

d = 'flood'
found = {'Low': None, 'Moderate': None, 'High': None, 'Very High': None}
attempts = 0
while not all(found.values()) and attempts < 20000:
    s = generate_random_sample(d)
    p = get_prob(d, s)
    l = _risk_label(p)
    if found[l] is None:
        found[l] = {"payload": s, "probability": round(p, 4)}
    attempts += 1
output[d] = found

print(json.dumps(output, indent=2))

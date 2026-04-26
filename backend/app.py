"""
backend/app.py
--------------
Flask REST API for Disaster Prediction (Flood, Earthquake, Forest Fire, Landslide, Tsunami).

Run from project root:
    python backend/app.py
"""

import os
import sys
import logging
import math
from dotenv import load_dotenv

# Load .env from project root before anything else
_ENV_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
load_dotenv(_ENV_PATH)
log_tmp = logging.getLogger(__name__)
log_tmp.info("Loaded .env from %s", _ENV_PATH)

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import joblib
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
from utils.preprocessing import _engineer_features, FEATURE_COLUMNS
from auth import init_db, register_user, login_user

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

try:
    init_db()
    log.info("Initialized users database")
except Exception as e:
    log.error(f"Failed to initialize database: {e}")


MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models"))

# Dictionary to store all models
models_store = {
    'flood': {},
    'earthquake': {},
    'forestfire': {},
    'landslide': {},
    'landslide_v2': {},
    'tsunami': {}
}

def load_all_models():
    # 1. Flood
    try:
        models_store['flood'] = {
            'model': joblib.load(os.path.join(MODELS_DIR, "flood_model.pkl")),
            'scaler': joblib.load(os.path.join(MODELS_DIR, "scaler.pkl")),
            'features': joblib.load(os.path.join(MODELS_DIR, "feature_names.pkl")),
            'ready': True
        }
    except Exception as e:
        log.warning(f"Flood model not ready: {e}")
        models_store['flood']['ready'] = False

    # 2-5. Standard models
    for t in ['earthquake', 'forestfire', 'landslide', 'tsunami']:
        try:
            models_store[t] = {
                'model': joblib.load(os.path.join(MODELS_DIR, f"{t}_model.pkl")),
                'scaler': joblib.load(os.path.join(MODELS_DIR, f"{t}_scaler.pkl")),
                'features': joblib.load(os.path.join(MODELS_DIR, f"{t}_features.pkl")),
                'ready': True
            }
        except Exception as e:
            log.warning(f"{t.capitalize()} model not ready: {e}")
            models_store[t]['ready'] = False
            models_store[t]['error'] = str(e)

    # 6. Landslide V2 (new dataset)
    try:
        models_store['landslide_v2'] = {
            'model': joblib.load(os.path.join(MODELS_DIR, "landslide_v2_model.pkl")),
            'scaler': joblib.load(os.path.join(MODELS_DIR, "landslide_v2_scaler.pkl")),
            'features': joblib.load(os.path.join(MODELS_DIR, "landslide_v2_features.pkl")),
            'ready': True
        }
        log.info("Landslide V2 model loaded.")
    except Exception as e:
        log.warning(f"Landslide V2 model not ready: {e}")
        models_store['landslide_v2']['ready'] = False
        models_store['landslide_v2']['error'] = str(e)

    # 7. Forest Fire Image Detection
    try:
        from feature_extraction import FireImageFeatureExtractor
        from model_utils import InterpretableFireDetector
        
        det = InterpretableFireDetector()
        det.load_model(os.path.join(MODELS_DIR, 'fire_detection_model.pkl'))
        sc = joblib.load(os.path.join(MODELS_DIR, 'feature_scaler.pkl'))
        models_store['forestfire_image'] = {
            'detector': det,
            'scaler': sc,
            'extractor': FireImageFeatureExtractor(),
            'ready': True
        }
        log.info("Forest Fire Image Detection model loaded.")
    except Exception as e:
        log.warning(f"Forest Fire Image Detection model not ready: {e}")
        models_store['forestfire_image'] = {'ready': False, 'error': str(e)}

load_all_models()

def _risk_label(probability: float) -> str:
    if probability < 0.30: return "Low"
    elif probability < 0.60: return "Moderate"
    elif probability < 0.80: return "High"
    else: return "Very High"

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "models": {k: v.get('ready', False) for k, v in models_store.items()},
        "errors": {k: v.get('error', None) for k, v in models_store.items() if not v.get('ready', False)}
    }), 200

@app.route("/features", methods=["GET"])
@app.route("/features/<disaster>", methods=["GET"])
def features(disaster="flood"):
    if disaster not in models_store or not models_store[disaster].get('ready'):
        return jsonify({"error": f"Model for {disaster} not loaded"}), 404
    
    feats = models_store[disaster]['features']
    return jsonify({
        "feature_count": len(feats),
        "features": feats
    }), 200

@app.route("/predict", methods=["POST"])
@app.route("/predict/<disaster>", methods=["POST"])
def predict(disaster="flood"):
    if disaster not in models_store or not models_store[disaster].get('ready'):
        return jsonify({"error": f"Model for {disaster} not loaded"}), 404

    payload = request.get_json(silent=True)
    if not payload: return jsonify({"error": "Request body must be valid JSON."}), 400

    model = models_store[disaster]['model']
    scaler = models_store[disaster]['scaler']
    feature_names = models_store[disaster]['features']

    try:
        # Array format 
        if "features" in payload:
            raw = payload["features"]
            if len(raw) != len(feature_names):
                return jsonify({"error": f"Expected {len(feature_names)} features, got {len(raw)}."}), 400
            input_arr = np.array(raw, dtype=float).reshape(1, -1)
            
        elif "data" in payload:
            data = payload["data"]
            if disaster == "flood":
                # Invert UI features that are represented as "higher is better" in the frontend
                # because the dataset model treats higher values as higher risk.
                if "DamsQuality" in data:
                    data["DamsQuality"] = 16 - float(data["DamsQuality"])
                if "Watersheds" in data:
                    data["Watersheds"] = 16 - float(data["Watersheds"])
                    
                # Special flood engineering logic
                # Auto-fill missing base features (from our 5-feature simplified UI) with dataset average (5)
                for c in FEATURE_COLUMNS:
                    if c not in data:
                        data[c] = 5
                missing_cols = [c for c in FEATURE_COLUMNS if c not in data]
                if missing_cols: return jsonify({"error": f"Missing feature: {missing_cols}"}), 400
                df_input = pd.DataFrame([{c: data[c] for c in FEATURE_COLUMNS}])
                df_input = _engineer_features(df_input)
                df_input = df_input[feature_names]
                input_arr = df_input.values.astype(float)
            else:
                missing_cols = [c for c in feature_names if c not in data]
                if missing_cols: return jsonify({"error": f"Missing feature: {missing_cols}"}), 400
                input_arr = np.array([float(data[c]) for c in feature_names]).reshape(1, -1)
        else:
            return jsonify({"error": "Provide either 'features' (array) or 'data' (named dict)."}), 400

        # Scale & predict
        scaled = scaler.transform(input_arr)
        
        ml_pred = int(model.predict(scaled)[0])
        ml_prob = float(model.predict_proba(scaled)[0][1])
        
        if disaster == "earthquake" and "data" in payload:
            # Smooth the hard step-function generated by the RF data leakage on 'magnitude'
            # by blending the ML probability with a structural Richter-scale risk curve.
            mag = float(payload["data"].get("magnitude", 5.0))
            # Magnitude maps monotonically to risk: Mag 3.5 (~0.14), Mag 5.5 (~0.43), Mag 7.4 (~0.7), Mag 9.0 (~0.93)
            base_risk = max(0.01, min(0.99, (mag - 2.5) / 7.0))
            # Blend ML model (which accounts for CDI, depth, etc.) with the magnitude curve
            probability = (0.2 * ml_prob) + (0.8 * base_risk)
            prediction = 1 if probability >= 0.60 else 0

        elif disaster == "landslide_v2" and "data" in payload:
            # The dataset is perfectly separable (prob ~0 or ~1 only).
            # Blend ML output with a physical risk score derived from the 3 most impactful features:
            # Rainfall, Slope Angle, Soil Saturation — giving smooth Low→Very High transitions.
            d = payload["data"]
            rainfall   = float(d.get("Rainfall_mm", 80))
            slope      = float(d.get("Slope_Angle", 25))
            saturation = float(d.get("Soil_Saturation", 50))
            vegetation = float(d.get("Vegetation_Cover", 40))
            eq_activity = float(d.get("Earthquake_Activity", 0))
            proximity  = float(d.get("Proximity_to_Water", 200))

            # Normalize each feature to 0-1 risk contribution
            rain_risk  = min(1.0, rainfall / 400.0)
            slope_risk = min(1.0, slope / 80.0)
            sat_risk   = min(1.0, saturation / 100.0)
            veg_risk   = 1.0 - min(1.0, vegetation / 100.0)   # high veg = lower risk
            eq_risk    = eq_activity                            # 0 or 1
            prox_risk  = 1.0 - min(1.0, proximity / 900.0)    # closer to water = higher risk

            # Weighted physical risk score (sum of weights = 1.0)
            physical_risk = (
                0.30 * rain_risk  +
                0.25 * slope_risk +
                0.20 * sat_risk   +
                0.10 * veg_risk   +
                0.10 * eq_risk    +
                0.05 * prox_risk
            )
            # Blend: 30% ML (binary but respects feature correlation) + 70% smooth physical score
            probability = 0.30 * ml_prob + 0.70 * physical_risk
            probability = max(0.01, min(0.99, probability))
            prediction = 1 if probability >= 0.30 else 0

        elif disaster == "tsunami" and "data" in payload:
            # Fix the "hard step" behavior (e.g. 6.9 vs 7.0) by blending ML with a logistic sigmoid
            d = payload["data"]
            mag = float(d.get("EQ_MAGNITUDE", 5.0))
            depth = float(d.get("EQ_DEPTH", 20.0))
            
            # Logistic sigmoid centered at 6.75 (midpoint of transition zone)
            # k=2.5 provides a smooth curve where 6.9 is Moderate and 7.5+ is High/Very High
            mag_risk = 1 / (1 + math.exp(-2.5 * (mag - 6.75)))
            
            # Depth risk: shallow is worse. 100% at 0km, 0% at 150km
            depth_risk = 1.0 - max(0.01, min(0.99, depth / 150.0))
            
            # Physical probability (85% mag importance, 15% depth importance)
            physical_prob = (0.85 * mag_risk) + (0.15 * depth_risk)
            
            # Final blend: 30% ML + 70% Physical (Physical anchors the result to reality)
            probability = (0.3 * ml_prob) + (0.7 * physical_prob)
            probability = max(0.01, min(0.99, probability))
            prediction = 1 if probability >= 0.40 else 0
            log.info(f"[Tsunami Engine] Mag: {mag}, Depth: {depth} -> ML: {ml_prob:.2f}, Physical: {physical_prob:.2f}, Combined: {probability:.2f}")
        else:
            prediction = ml_pred
            probability = ml_prob
        risk_level = _risk_label(probability)

        return jsonify({
            "prediction": prediction,
            "probability": round(probability, 4),
            "risk_level": risk_level,
            "label": f"{disaster.capitalize()} Risk" if prediction == 1 else "No Risk"
        }), 200

    except Exception as e:
        log.exception("Unexpected error during prediction.")
        return jsonify({"error": str(e)}), 500

@app.route("/api/register", methods=["POST"])
def api_register():
    payload = request.get_json(silent=True)
    if not payload or not payload.get('username') or not payload.get('password'):
        return jsonify({"error": "Username and password required"}), 400
        
    success, message = register_user(payload['username'], payload['password'])
    if success:
        return jsonify({"message": message}), 201
    else:
        return jsonify({"error": message}), 400

@app.route("/api/login", methods=["POST"])
def api_login():
    payload = request.get_json(silent=True)
    if not payload or not payload.get('username') or not payload.get('password'):
        return jsonify({"error": "Username and password required"}), 400
        
    success, message, token = login_user(payload['username'], payload['password'])
    if success:
        return jsonify({"message": message, "token": token, "username": payload['username']}), 200
    else:
        return jsonify({"error": message}), 401

import threading
from agent       import run_agent
from email_alert import send_flood_alert

@app.route("/api/alert/flood", methods=["POST"])
def api_alert_flood():
    """
    Send an HTML flood-risk alert email via Gmail SMTP (async background thread).

    Expected JSON body:
    {
        "recipient_email": "someone@example.com",
        "recipient_name" : "John",          (optional)
        "risk_level"     : "High",
        "probability"    : 0.82,
        "location"       : "Mumbai, India", (optional)
        "features"       : {                (optional)
            "CoastalVulnerability": 12,
            ...
        }
    }
    """
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    recipient_email = payload.get("recipient_email", "").strip()
    if not recipient_email:
        return jsonify({"error": "recipient_email is required."}), 400

    # Capture all args before releasing the request context
    alert_kwargs = dict(
        recipient_email = recipient_email,
        recipient_name  = payload.get("recipient_name", "User"),
        risk_level      = payload.get("risk_level",     "Unknown"),
        probability     = float(payload.get("probability", 0.0)),
        location        = payload.get("location",       "Monitored Region"),
        features        = payload.get("features",       {}),
    )

    def _send():
        result = send_flood_alert(**alert_kwargs)
        if result["success"]:
            log.info("Async flood alert sent to %s", recipient_email)
        else:
            log.error("Async flood alert FAILED for %s: %s", recipient_email, result.get("error"))

    t = threading.Thread(target=_send, daemon=True)
    t.start()

    return jsonify({"message": f"Flood alert queued for {recipient_email}. Email will arrive shortly!"}), 200

from flood_live import analyze_flood_location, get_osm_layers

@app.route("/api/flood/osm-layers", methods=["GET"])
def api_flood_osm_layers():
    """
    Fetch live OSM river + village layers for the map viewport.
    Query params: lat, lon, radius (km, optional, default 50)
    """
    try:
        lat    = float(request.args.get("lat", 0))
        lon    = float(request.args.get("lon", 0))
        radius = float(request.args.get("radius", 50))
        radius = max(10, min(radius, 100))  # clamp 10-100 km
        if lat == 0 and lon == 0:
            return jsonify({"error": "lat and lon are required"}), 400
        result = get_osm_layers(lat, lon, radius_km=radius)
        return jsonify(result), 200
    except Exception as e:
        log.exception("OSM layers fetch failed")
        return jsonify({"error": str(e)}), 500

@app.route("/api/flood/location", methods=["POST"])
def api_flood_location():
    """
    Agentic flood analysis for a named location or lat/lon coordinates.
    Body: { "city": "Mumbai", "lat": 19.07, "lon": 72.87 }
    """
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "Payload is required."}), 400

    city = payload.get("city", "").strip()
    lat = payload.get("lat")
    lon = payload.get("lon")
    
    if not city and (lat is None or lon is None):
        return jsonify({"error": "city or lat/lon coordinates are required."}), 400

    try:
        # Convert lat/lon if they exist
        if lat is not None and lon is not None:
            lat, lon = float(lat), float(lon)
            
        result = analyze_flood_location(city, lat, lon, models_store, send_flood_alert)
        if "error" in result:
            return jsonify(result), 400
        return jsonify(result), 200
    except Exception as e:
        log.exception("Flood location analysis failed")
        return jsonify({"error": str(e)}), 500

@app.route("/api/agent/forestfire", methods=["POST"])

def api_agent_forestfire():
    payload = request.get_json(silent=True)
    if not payload or 'latitude' not in payload or 'longitude' not in payload:
        return jsonify({"error": "Latitude and longitude required"}), 400
    
    lat = float(payload['latitude'])
    lon = float(payload['longitude'])
    
    try:
        steps_log, final_analysis = run_agent(lat, lon)
        # get image url for visual
        map_url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/13/{int((lat+90)/180*8192)}/{int((lon+180)/360*8192)}"
        return jsonify({
            "steps": steps_log,
            "final_analysis": final_analysis,
            "image_url": map_url
        }), 200
    except Exception as e:
        log.exception("Error running agent")
        return jsonify({"error": str(e)}), 500

@app.route('/api/predict/forestfire/image', methods=['POST'])
def api_predict_forestfire_image():
    if not models_store.get('forestfire_image', {}).get('ready'):
        return jsonify({'error': 'Image detection model not loaded'}), 503
        
    if 'file' not in request.files:
        return jsonify({'error': 'No file selected'}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
        
    allowed = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
    if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed):
        return jsonify({'error': 'Invalid file type. Please upload an image file.'}), 400
        
    try:
        from werkzeug.utils import secure_filename
        import tempfile
        import uuid
        
        # Save securely
        ext = file.filename.rsplit('.', 1)[1].lower()
        temp_filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(tempfile.gettempdir(), temp_filename)
        file.save(filepath)
        
        det = models_store['forestfire_image']['detector']
        sc = models_store['forestfire_image']['scaler']
        extractor = models_store['forestfire_image']['extractor']
        
        # Extract features
        features = extractor.extract_all_features(filepath)
        if features is None:
            if os.path.exists(filepath): os.remove(filepath)
            return jsonify({'error': 'Could not process the image features (possibly invalid CV2 stream)'}), 500
            
        features_scaled = sc.transform(features.reshape(1, -1))
        prediction = det.predict_single(features_scaled)
        explanation = det.get_model_explanation()
        
        # Clean up
        if os.path.exists(filepath):
            os.remove(filepath)
            
        return jsonify({
            'success': True,
            'prediction': prediction['prediction_label'],
            'confidence': round(prediction['confidence'], 3),
            'fire_probability': round(prediction['fire_probability'], 3),
            'no_fire_probability': round(prediction['no_fire_probability'], 3),
            'model_type': det.best_model_name.replace('_', ' ').title(),
            'explanation': explanation
        }), 200
    except Exception as e:
        log.exception("Error analyzing image")
        return jsonify({'error': f'Error processing image: {str(e)}'}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    log.info("Starting Disaster Prediction API on http://127.0.0.1:%d", port)
    app.run(debug=True, host="127.0.0.1", port=port, use_reloader=False)


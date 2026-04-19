"""
Flask Web Application for Forest Fire Detection
User-friendly interface for fire detection using interpretable ML
"""

import os
import numpy as np
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from pathlib import Path
import joblib
import json

from feature_extraction import FireImageFeatureExtractor
from model_utils import InterpretableFireDetector

app = Flask(__name__)
app.config['SECRET_KEY'] = 'forest_fire_detection_2024'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configuration
UPLOAD_FOLDER = Path('static/uploads')
MODELS_FOLDER = Path('models')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Create directories
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
MODELS_FOLDER.mkdir(exist_ok=True)

# Global variables for model and scaler
detector = None
scaler = None
extractor = None

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_model():
    """Load the trained model and scaler"""
    global detector, scaler, extractor
    
    model_path = MODELS_FOLDER / 'fire_detection_model.pkl'
    scaler_path = MODELS_FOLDER / 'feature_scaler.pkl'
    
    if not model_path.exists() or not scaler_path.exists():
        return False
    
    try:
        detector = InterpretableFireDetector()
        detector.load_model(model_path)
        scaler = joblib.load(scaler_path)
        extractor = FireImageFeatureExtractor()
        return True
    except Exception as e:
        print(f"Error loading model: {e}")
        return False

@app.route('/')
def index():
    """Main page"""
    model_loaded = detector is not None
    return render_template('index.html', model_loaded=model_loaded)

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and prediction"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file selected'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'})
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Please upload an image file.'})
    
    if detector is None:
        return jsonify({'error': 'Model not loaded. Please train the model first.'})
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = UPLOAD_FOLDER / filename
        file.save(filepath)
        
        # Extract features
        features = extractor.extract_all_features(str(filepath))
        if features is None:
            return jsonify({'error': 'Could not process the image'})
        
        # Scale features and predict
        features_scaled = scaler.transform(features.reshape(1, -1))
        prediction = detector.predict_single(features_scaled)
        
        # Get model explanation
        explanation = detector.get_model_explanation()
        
        return jsonify({
            'success': True,
            'filename': filename,
            'prediction': prediction['prediction_label'],
            'confidence': round(prediction['confidence'], 3),
            'fire_probability': round(prediction['fire_probability'], 3),
            'no_fire_probability': round(prediction['no_fire_probability'], 3),
            'model_type': detector.best_model_name.replace('_', ' ').title(),
            'explanation': explanation
        })
        
    except Exception as e:
        return jsonify({'error': f'Error processing image: {str(e)}'})

@app.route('/model_info')
def model_info():
    """Get model information"""
    if detector is None:
        return jsonify({'error': 'Model not loaded'})
    
    return jsonify({
        'model_name': detector.best_model_name.replace('_', ' ').title(),
        'explanation': detector.get_model_explanation(),
        'feature_count': len(detector.feature_names) if detector.feature_names else 0
    })

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/train_status')
def train_status():
    """Check if model is trained"""
    model_exists = (MODELS_FOLDER / 'fire_detection_model.pkl').exists()
    return jsonify({'model_trained': model_exists})

@app.route('/visualizations')
def visualizations():
    """Show model visualizations"""
    viz_files = []
    
    # Check for visualization files
    viz_names = ['confusion_matrix.png', 'feature_importance.png', 'decision_tree.png']
    for viz_name in viz_names:
        viz_path = MODELS_FOLDER / viz_name
        if viz_path.exists():
            viz_files.append({
                'name': viz_name.replace('_', ' ').replace('.png', '').title(),
                'filename': viz_name
            })
    
    return render_template('visualizations.html', visualizations=viz_files)

@app.route('/models/<filename>')
def model_file(filename):
    """Serve model visualization files"""
    return send_from_directory(MODELS_FOLDER, filename)

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return jsonify({'error': 'File too large. Maximum size is 16MB.'}), 413

if __name__ == '__main__':
    print("Starting Forest Fire Detection Web Application")
    print("=" * 50)
    
    # Try to load the model
    if load_model():
        print("[SUCCESS] Model loaded successfully")
        print(f"[SUCCESS] Model type: {detector.best_model_name}")
    else:
        print("[WARNING] Model not found. Please run train_model.py first.")
        print("  The application will still start, but predictions won't work.")
    
    print("\nStarting web server...")
    print("Open your browser and go to: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

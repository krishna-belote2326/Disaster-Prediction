"""
Training Script for Forest Fire Detection Model
Trains interpretable ML models on wildfire detection dataset
"""

import os
import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib

from feature_extraction import FireImageFeatureExtractor
from model_utils import InterpretableFireDetector

def load_dataset(data_dir="Training and Validation"):
    """
    Load and prepare the real wildfire dataset
    """
    data_path = Path(data_dir)
    
    if not data_path.exists():
        print(f"Data directory {data_dir} not found!")
        print("Please ensure you have the Training and Validation folder with real dataset.")
        return None, None, None
    
    # Look for fire and nofire directories (real dataset structure)
    fire_dir = data_path / "fire"
    no_fire_dir = data_path / "nofire"
    
    # Alternative directory structures
    if not fire_dir.exists() or not no_fire_dir.exists():
        # Look for other possible structures
        subdirs = [d for d in data_path.iterdir() if d.is_dir()]
        print(f"Available directories: {[d.name for d in subdirs]}")
        
        # Try to find fire-related directories
        fire_keywords = ['fire', 'wildfire', 'forest_fire', 'positive', '1']
        no_fire_keywords = ['no_fire', 'nofire', 'normal', 'negative', '0']
        
        for subdir in subdirs:
            if any(keyword in subdir.name.lower() for keyword in fire_keywords):
                fire_dir = subdir
            elif any(keyword in subdir.name.lower() for keyword in no_fire_keywords):
                no_fire_dir = subdir
    
    if not fire_dir.exists() or not no_fire_dir.exists():
        print("Could not find fire and nofire directories!")
        print("Please ensure your data is organized as:")
        print("  Training and Validation/fire/ (fire images)")
        print("  Training and Validation/nofire/ (non-fire images)")
        return None, None, None
    
    # Get image paths and labels
    image_paths = []
    labels = []
    
    # Fire images (label = 1)
    fire_images = list(fire_dir.glob("*.jpg")) + list(fire_dir.glob("*.png")) + list(fire_dir.glob("*.jpeg"))
    
    # No fire images (label = 0)
    no_fire_images = list(no_fire_dir.glob("*.jpg")) + list(no_fire_dir.glob("*.png")) + list(no_fire_dir.glob("*.jpeg"))
    
    # Sample data for efficient training (use subset for faster training)
    max_samples_per_class = 400  # Limit to 400 samples per class for efficiency
    
    # Sample fire images
    if len(fire_images) > max_samples_per_class:
        import random
        random.seed(42)
        fire_images = random.sample(fire_images, max_samples_per_class)
    
    # Sample no-fire images
    if len(no_fire_images) > max_samples_per_class:
        import random
        random.seed(42)
        no_fire_images = random.sample(no_fire_images, max_samples_per_class)
    
    # Add to paths and labels
    for img_path in fire_images:
        image_paths.append(str(img_path))
        labels.append(1)
    
    for img_path in no_fire_images:
        image_paths.append(str(img_path))
        labels.append(0)
    
    print(f"Dataset loaded (sampled for efficiency):")
    print(f"  Fire images: {len(fire_images)}")
    print(f"  No fire images: {len(no_fire_images)}")
    print(f"  Total images: {len(image_paths)}")
    
    return image_paths, labels, len(fire_images), len(no_fire_images)

def extract_features_from_dataset(image_paths, labels):
    """
    Extract features from all images in the dataset
    """
    print("\nExtracting features from images...")
    print("This may take a while depending on dataset size...")
    
    extractor = FireImageFeatureExtractor()
    
    features_list = []
    valid_labels = []
    failed_images = 0
    
    for i, (img_path, label) in enumerate(zip(image_paths, labels)):
        if i % 100 == 0:
            print(f"Processing image {i+1}/{len(image_paths)}")
        
        features = extractor.extract_all_features(img_path)
        
        if features is not None:
            features_list.append(features)
            valid_labels.append(label)
        else:
            failed_images += 1
    
    print(f"\nFeature extraction completed!")
    print(f"  Successful: {len(features_list)} images")
    print(f"  Failed: {failed_images} images")
    
    if len(features_list) == 0:
        print("No features extracted! Check your images.")
        return None, None, None
    
    # Convert to numpy arrays
    X = np.array(features_list)
    y = np.array(valid_labels)
    feature_names = extractor.get_feature_names()
    
    print(f"  Feature matrix shape: {X.shape}")
    print(f"  Number of features: {len(feature_names)}")
    
    return X, y, feature_names

def train_and_evaluate_models(X, y, feature_names):
    """
    Train and evaluate interpretable ML models with improved validation
    """
    print("\n" + "="*60)
    print("TRAINING INTERPRETABLE ML MODELS")
    print("="*60)
    
    # Split the data with stratification for balanced classes
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    
    print(f"Training set: {X_train.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    print(f"Fire samples in train: {np.sum(y_train)} ({np.sum(y_train)/len(y_train)*100:.1f}%)")
    print(f"Fire samples in test: {np.sum(y_test)} ({np.sum(y_test)/len(y_test)*100:.1f}%)")
    
    # Scale features with robust scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    print(f"Feature scaling completed. Shape: {X_train_scaled.shape}")
    
    # Create and train models
    detector = InterpretableFireDetector()
    detector.create_models()
    
    # Train models
    results = detector.train_models(X_train_scaled, y_train, feature_names)
    
    # Evaluate best model
    evaluation = detector.evaluate_model(X_test_scaled, y_test)
    
    # Create visualizations
    print("\nCreating visualizations...")
    
    # Create models directory
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    # Plot confusion matrix
    detector.plot_confusion_matrix(y_test, evaluation['predictions'], 
                                 save_path=models_dir / "confusion_matrix.png")
    
    # Plot feature importance
    detector.plot_feature_importance(top_n=20, 
                                   save_path=models_dir / "feature_importance.png")
    
    # Plot decision tree if applicable
    if detector.best_model_name == 'decision_tree':
        detector.plot_decision_tree(max_depth=3, 
                                  save_path=models_dir / "decision_tree.png")
    
    # Save model and scaler
    detector.save_model(models_dir / "fire_detection_model.pkl")
    joblib.dump(scaler, models_dir / "feature_scaler.pkl")
    
    print(f"\nModel saved to {models_dir / 'fire_detection_model.pkl'}")
    print(f"Scaler saved to {models_dir / 'feature_scaler.pkl'}")
    
    # Print model explanation
    print("\n" + "="*60)
    print("MODEL EXPLANATION")
    print("="*60)
    print(detector.get_model_explanation())
    
    return detector, scaler, evaluation

def create_sample_predictions():
    """
    Create sample predictions for testing
    """
    print("\nCreating sample predictions...")
    
    # Load model and scaler
    models_dir = Path("models")
    
    if not (models_dir / "fire_detection_model.pkl").exists():
        print("No trained model found!")
        return
    
    detector = InterpretableFireDetector()
    detector.load_model(models_dir / "fire_detection_model.pkl")
    scaler = joblib.load(models_dir / "feature_scaler.pkl")
    
    # Test with a few sample images
    data_dir = Path("data")
    fire_dir = data_dir / "fire"
    no_fire_dir = data_dir / "no_fire"
    
    extractor = FireImageFeatureExtractor()
    
    sample_images = []
    if fire_dir.exists():
        fire_samples = list(fire_dir.glob("*.jpg"))[:2]
        sample_images.extend([(img, "Fire") for img in fire_samples])
    
    if no_fire_dir.exists():
        no_fire_samples = list(no_fire_dir.glob("*.jpg"))[:2]
        sample_images.extend([(img, "No Fire") for img in no_fire_samples])
    
    print("\nSample Predictions:")
    print("-" * 50)
    
    for img_path, true_label in sample_images:
        features = extractor.extract_all_features(str(img_path))
        if features is not None:
            features_scaled = scaler.transform(features.reshape(1, -1))
            prediction = detector.predict_single(features_scaled)
            
            print(f"Image: {img_path.name}")
            print(f"True Label: {true_label}")
            print(f"Predicted: {prediction['prediction_label']}")
            print(f"Confidence: {prediction['confidence']:.3f}")
            print(f"Fire Probability: {prediction['fire_probability']:.3f}")
            print("-" * 30)

def main():
    """
    Main training pipeline
    """
    print("Forest Fire Detection Model Training")
    print("="*50)
    
    # Load dataset
    image_paths, labels, fire_count, no_fire_count = load_dataset()
    
    if image_paths is None:
        return
    
    # Check class balance
    print(f"\nClass distribution:")
    print(f"  Fire: {fire_count} ({fire_count/(fire_count+no_fire_count)*100:.1f}%)")
    print(f"  No Fire: {no_fire_count} ({no_fire_count/(fire_count+no_fire_count)*100:.1f}%)")
    
    # Extract features
    X, y, feature_names = extract_features_from_dataset(image_paths, labels)
    
    if X is None:
        return
    
    # Train models
    detector, scaler, evaluation = train_and_evaluate_models(X, y, feature_names)
    
    # Create sample predictions
    create_sample_predictions()
    
    print("\n" + "="*60)
    print("TRAINING COMPLETED SUCCESSFULLY!")
    print("="*60)
    print(f"Best Model: {detector.best_model_name}")
    print(f"Test Accuracy: {evaluation['accuracy']:.4f}")
    print("\nFiles created:")
    print("- models/fire_detection_model.pkl")
    print("- models/feature_scaler.pkl")
    print("- models/confusion_matrix.png")
    print("- models/feature_importance.png")
    print("\nYou can now run the web application with: python app.py")

if __name__ == "__main__":
    main()

"""
Model Utilities for Forest Fire Detection
Includes interpretable ML models and evaluation functions
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.metrics import precision_recall_curve, roc_curve, auc
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
from pathlib import Path

class InterpretableFireDetector:
    """
    Interpretable ML models for fire detection
    """
    
    def __init__(self):
        self.models = {}
        self.feature_names = None
        self.best_model = None
        self.best_model_name = None
        
    def create_models(self):
        """
        Create improved interpretable ML models with better regularization
        """
        self.models = {
            'decision_tree': DecisionTreeClassifier(
                max_depth=15,
                min_samples_split=50,
                min_samples_leaf=20,
                max_features='sqrt',
                random_state=42,
                class_weight='balanced',
                criterion='gini'
            ),
            'logistic_regression': LogisticRegression(
                max_iter=2000,
                random_state=42,
                class_weight='balanced',
                C=0.1,  # Stronger regularization
                penalty='l2',
                solver='liblinear'
            ),
            'random_forest': RandomForestClassifier(
                n_estimators=100,
                max_depth=12,
                min_samples_split=50,
                min_samples_leaf=20,
                max_features='sqrt',
                random_state=42,
                class_weight='balanced',
                bootstrap=True,
                oob_score=True
            )
        }
        
    def train_models(self, X_train, y_train, feature_names=None):
        """
        Train all models and select the best one
        """
        self.feature_names = feature_names
        results = {}
        
        print("Training interpretable ML models...")
        print("=" * 50)
        
        for name, model in self.models.items():
            print(f"\nTraining {name}...")
            
            # Train model
            model.fit(X_train, y_train)
            
            # Cross-validation
            cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='accuracy')
            
            results[name] = {
                'model': model,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std()
            }
            
            print(f"CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        # Select best model based on CV score
        best_name = max(results.keys(), key=lambda k: results[k]['cv_mean'])
        self.best_model = results[best_name]['model']
        self.best_model_name = best_name
        
        print(f"\nBest model: {best_name}")
        print(f"Best CV accuracy: {results[best_name]['cv_mean']:.4f}")
        
        return results
    
    def evaluate_model(self, X_test, y_test):
        """
        Evaluate the best model
        """
        if self.best_model is None:
            raise ValueError("No model trained yet!")
        
        # Predictions
        y_pred = self.best_model.predict(X_test)
        y_pred_proba = self.best_model.predict_proba(X_test)[:, 1]
        
        # Metrics
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\nModel Evaluation - {self.best_model_name}")
        print("=" * 50)
        print(f"Accuracy: {accuracy:.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=['No Fire', 'Fire']))
        
        return {
            'accuracy': accuracy,
            'predictions': y_pred,
            'probabilities': y_pred_proba,
            'classification_report': classification_report(y_test, y_pred, output_dict=True)
        }
    
    def plot_confusion_matrix(self, y_test, y_pred, save_path=None):
        """
        Plot confusion matrix
        """
        cm = confusion_matrix(y_test, y_pred)
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=['No Fire', 'Fire'],
                   yticklabels=['No Fire', 'Fire'])
        plt.title(f'Confusion Matrix - {self.best_model_name}')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return plt.gcf()
    
    def plot_feature_importance(self, top_n=20, save_path=None):
        """
        Plot feature importance for interpretability
        """
        if self.best_model is None:
            raise ValueError("No model trained yet!")
        
        # Get feature importance
        if hasattr(self.best_model, 'feature_importances_'):
            importance = self.best_model.feature_importances_
        elif hasattr(self.best_model, 'coef_'):
            importance = np.abs(self.best_model.coef_[0])
        else:
            print("Model doesn't support feature importance")
            return None
        
        # Create feature importance dataframe
        if self.feature_names and len(self.feature_names) == len(importance):
            feature_df = pd.DataFrame({
                'feature': self.feature_names,
                'importance': importance
            }).sort_values('importance', ascending=False)
        else:
            # Handle length mismatch by using generic names
            feature_df = pd.DataFrame({
                'feature': [f'Feature_{i}' for i in range(len(importance))],
                'importance': importance
            }).sort_values('importance', ascending=False)
        
        # Plot top features
        plt.figure(figsize=(12, 8))
        top_features = feature_df.head(top_n)
        
        sns.barplot(data=top_features, x='importance', y='feature', palette='viridis')
        plt.title(f'Top {top_n} Most Important Features - {self.best_model_name}')
        plt.xlabel('Feature Importance')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return plt.gcf(), feature_df
    
    def plot_decision_tree(self, max_depth=3, save_path=None):
        """
        Visualize decision tree for interpretability
        """
        if self.best_model_name != 'decision_tree':
            print("Decision tree visualization only available for decision tree model")
            return None
        
        plt.figure(figsize=(20, 12))
        
        # Simplified tree for visualization
        simple_tree = DecisionTreeClassifier(
            max_depth=max_depth,
            min_samples_split=20,
            random_state=42
        )
        
        # Use the same training data (would need to be passed)
        # For now, just plot the trained tree structure
        plot_tree(self.best_model, 
                 max_depth=max_depth,
                 feature_names=self.feature_names[:20] if self.feature_names else None,
                 class_names=['No Fire', 'Fire'],
                 filled=True,
                 rounded=True,
                 fontsize=10)
        
        plt.title(f'Decision Tree Visualization (max_depth={max_depth})')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return plt.gcf()
    
    def save_model(self, filepath):
        """
        Save the trained model
        """
        if self.best_model is None:
            raise ValueError("No model trained yet!")
        
        model_data = {
            'model': self.best_model,
            'model_name': self.best_model_name,
            'feature_names': self.feature_names
        }
        
        joblib.dump(model_data, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath):
        """
        Load a trained model
        """
        model_data = joblib.load(filepath)
        self.best_model = model_data['model']
        self.best_model_name = model_data['model_name']
        self.feature_names = model_data['feature_names']
        
        print(f"Model loaded: {self.best_model_name}")
    
    def predict_single(self, features):
        """
        Predict for a single image
        """
        if self.best_model is None:
            raise ValueError("No model trained yet!")
        
        # Ensure features is 2D array
        if len(features.shape) == 1:
            features = features.reshape(1, -1)
        
        prediction = self.best_model.predict(features)[0]
        probability = self.best_model.predict_proba(features)[0]
        
        return {
            'prediction': int(prediction),
            'prediction_label': 'Fire' if prediction == 1 else 'No Fire',
            'confidence': float(max(probability)),
            'fire_probability': float(probability[1]),
            'no_fire_probability': float(probability[0])
        }
    
    def get_model_explanation(self):
        """
        Get human-readable explanation of the model
        """
        if self.best_model is None:
            return "No model trained yet!"
        
        explanation = f"""
Model Type: {self.best_model_name.replace('_', ' ').title()}

Model Characteristics:
"""
        
        if self.best_model_name == 'decision_tree':
            explanation += f"""
- Uses a tree-like structure to make decisions
- Maximum depth: {self.best_model.max_depth}
- Minimum samples per split: {self.best_model.min_samples_split}
- Easy to interpret and visualize
- Makes decisions based on feature thresholds
"""
        
        elif self.best_model_name == 'logistic_regression':
            explanation += f"""
- Uses linear combination of features
- Regularization parameter C: {self.best_model.C}
- Provides probability estimates
- Coefficients indicate feature importance
- Good for understanding feature relationships
"""
        
        elif self.best_model_name == 'random_forest':
            explanation += f"""
- Ensemble of {self.best_model.n_estimators} decision trees
- Maximum depth per tree: {self.best_model.max_depth}
- Reduces overfitting through averaging
- Provides feature importance rankings
- More robust but less interpretable than single tree
"""
        
        return explanation

if __name__ == "__main__":
    # Test model utilities
    detector = InterpretableFireDetector()
    detector.create_models()
    
    print("Interpretable Fire Detection Models Created:")
    for name in detector.models.keys():
        print(f"- {name.replace('_', ' ').title()}")

"""
Feature Extraction Module for Forest Fire Detection
Extracts interpretable features from images for ML models
"""

import cv2
import numpy as np
from skimage.feature import hog
from skimage import exposure
import matplotlib.pyplot as plt

class FireImageFeatureExtractor:
    """
    Extract interpretable features from images for fire detection
    """
    
    def __init__(self, target_size=(128, 128)):
        self.target_size = target_size
        
    def preprocess_image(self, image_path):
        """
        Load and preprocess image
        """
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")
            
        # Convert BGR to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Resize image
        image = cv2.resize(image, self.target_size)
        
        return image
    
    def extract_color_features(self, image):
        """
        Extract enhanced color-based features for better fire detection
        """
        features = []
        
        # Convert to different color spaces
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        
        # RGB channel statistics with better fire discrimination
        for i, channel in enumerate(['R', 'G', 'B']):
            channel_data = image[:, :, i]
            features.extend([
                np.mean(channel_data),      # Mean intensity
                np.std(channel_data),       # Standard deviation
                np.max(channel_data),       # Maximum intensity
                np.percentile(channel_data, 90),  # 90th percentile (high intensity)
                np.percentile(channel_data, 10),  # 10th percentile (low intensity)
                np.median(channel_data),    # Median for robustness
            ])
        
        # Enhanced HSV features for better fire detection
        h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
        
        # More precise fire hue detection (red-orange-yellow range)
        fire_hue_mask1 = (h >= 0) & (h <= 25)   # Red range
        fire_hue_mask2 = (h >= 155) & (h <= 180) # Red range (wrap around)
        fire_hue_mask3 = (h >= 25) & (h <= 35)   # Orange-yellow range
        
        # High saturation and brightness for actual fire
        high_sat_mask = s > 100  # High saturation
        high_val_mask = v > 150  # High brightness
        
        # Combine conditions for better fire detection
        fire_mask = (fire_hue_mask1 | fire_hue_mask2 | fire_hue_mask3) & high_sat_mask & high_val_mask
        fire_pixels = np.sum(fire_mask)
        total_pixels = h.shape[0] * h.shape[1]
        
        # Red-dominant pixels (R > G and R > B)
        red_dominant = (image[:, :, 0] > image[:, :, 1]) & (image[:, :, 0] > image[:, :, 2])
        red_dominant_ratio = np.sum(red_dominant) / total_pixels
        
        features.extend([
            np.mean(h),                    # Mean hue
            np.mean(s),                    # Mean saturation
            np.mean(v),                    # Mean value/brightness
            fire_pixels / total_pixels,    # Proportion of fire-colored pixels
            np.std(s),                     # Saturation variation
            np.max(v),                     # Maximum brightness
            np.mean(s[s > 50]),           # Mean saturation of colorful pixels
            red_dominant_ratio,            # Red dominance ratio
            np.std(h),                     # Hue variation
            np.percentile(v, 95),         # Very high brightness percentile
        ])
        
        # Enhanced LAB color space features
        l, a, b = lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]
        
        # Fire typically has positive 'a' (red) and positive 'b' (yellow)
        fire_lab_mask = (a > 127) & (b > 127)  # Red-yellow in LAB space
        fire_lab_ratio = np.sum(fire_lab_mask) / total_pixels
        
        features.extend([
            np.mean(l),                    # Lightness
            np.mean(a),                    # Green-Red axis
            np.mean(b),                    # Blue-Yellow axis
            np.std(a),                     # Red-Green variation
            np.std(b),                     # Blue-Yellow variation
            fire_lab_ratio,                # Fire-like colors in LAB space
            np.percentile(a, 90),         # High red component
            np.percentile(b, 90),         # High yellow component
        ])
        
        return features
    
    def extract_texture_features(self, image):
        """
        Extract HOG (Histogram of Oriented Gradients) features
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Extract HOG features
        hog_features, hog_image = hog(
            gray,
            orientations=9,
            pixels_per_cell=(8, 8),
            cells_per_block=(2, 2),
            visualize=True,
            block_norm='L2-Hys'
        )
        
        return hog_features.tolist()
    
    def extract_edge_features(self, image):
        """
        Extract edge-based features
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Apply Canny edge detection
        edges = cv2.Canny(gray, 50, 150)
        
        # Edge statistics
        edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
        edge_mean = np.mean(edges)
        edge_std = np.std(edges)
        
        return [edge_density, edge_mean, edge_std]
    
    def extract_all_features(self, image_path):
        """
        Extract all features from an image
        """
        try:
            # Preprocess image
            image = self.preprocess_image(image_path)
            
            # Extract different types of features
            color_features = self.extract_color_features(image)
            texture_features = self.extract_texture_features(image)
            edge_features = self.extract_edge_features(image)
            
            # Combine all features
            all_features = color_features + texture_features + edge_features
            
            return np.array(all_features)
            
        except Exception as e:
            print(f"Error extracting features from {image_path}: {e}")
            return None
    
    def get_feature_names(self):
        """
        Get names of all extracted features for interpretability
        """
        color_names = []
        
        # RGB channel features
        for channel in ['R', 'G', 'B']:
            color_names.extend([
                f'{channel}_mean',
                f'{channel}_std',
                f'{channel}_max',
                f'{channel}_75percentile',
                f'{channel}_25percentile'
            ])
        
        # HSV features
        color_names.extend([
            'hue_mean',
            'saturation_mean',
            'value_mean',
            'fire_pixel_ratio',
            'saturation_std',
            'value_max'
        ])
        
        # LAB features
        color_names.extend([
            'lightness_mean',
            'green_red_mean',
            'blue_yellow_mean',
            'green_red_std',
            'blue_yellow_std'
        ])
        
        # HOG features (simplified naming)
        hog_names = [f'hog_feature_{i}' for i in range(324)]  # 9*4*9 = 324 features
        
        # Edge features
        edge_names = ['edge_density', 'edge_mean', 'edge_std']
        
        return color_names + hog_names + edge_names
    
    def visualize_features(self, image_path, save_path=None):
        """
        Visualize extracted features for interpretability
        """
        image = self.preprocess_image(image_path)
        
        # Create subplots
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        
        # Original image
        axes[0, 0].imshow(image)
        axes[0, 0].set_title('Original Image')
        axes[0, 0].axis('off')
        
        # HSV channels
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        axes[0, 1].imshow(hsv[:, :, 0], cmap='hsv')
        axes[0, 1].set_title('Hue Channel')
        axes[0, 1].axis('off')
        
        axes[0, 2].imshow(hsv[:, :, 1], cmap='gray')
        axes[0, 2].set_title('Saturation Channel')
        axes[0, 2].axis('off')
        
        # HOG visualization
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        _, hog_image = hog(gray, orientations=9, pixels_per_cell=(8, 8),
                          cells_per_block=(2, 2), visualize=True)
        
        axes[1, 0].imshow(hog_image, cmap='gray')
        axes[1, 0].set_title('HOG Features')
        axes[1, 0].axis('off')
        
        # Edge detection
        edges = cv2.Canny(gray, 50, 150)
        axes[1, 1].imshow(edges, cmap='gray')
        axes[1, 1].set_title('Edge Detection')
        axes[1, 1].axis('off')
        
        # Fire-colored pixels
        fire_hue_mask = ((hsv[:, :, 0] >= 0) & (hsv[:, :, 0] <= 30)) | \
                       ((hsv[:, :, 0] >= 150) & (hsv[:, :, 0] <= 180))
        axes[1, 2].imshow(fire_hue_mask, cmap='Reds')
        axes[1, 2].set_title('Fire-colored Pixels')
        axes[1, 2].axis('off')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig

if __name__ == "__main__":
    # Test feature extraction
    extractor = FireImageFeatureExtractor()
    
    print("Feature Extractor initialized")
    print(f"Total features extracted: {len(extractor.get_feature_names())}")
    print("\nFeature categories:")
    print("- Color features: 26")
    print("- HOG texture features: 324") 
    print("- Edge features: 3")
    print("- Total: 353 interpretable features")

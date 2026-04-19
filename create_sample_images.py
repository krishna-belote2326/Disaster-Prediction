r"""
Create sample images for testing the forest fire detection system
"""

import numpy as np
import cv2
from pathlib import Path
import matplotlib.pyplot as plt

def create_fire_like_image(width=256, height=256):
    """Create a synthetic fire-like image with red/orange colors"""
    # Create base image
    image = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Create fire-like patterns with red/orange colors
    for i in range(height):
        for j in range(width):
            # Create flame-like pattern
            flame_intensity = np.sin(j * 0.02) * np.cos(i * 0.01) + np.random.random() * 0.3
            
            if flame_intensity > 0.2:
                # Fire colors (red/orange/yellow)
                red = min(255, int(200 + flame_intensity * 55))
                green = min(255, int(flame_intensity * 150))
                blue = int(flame_intensity * 50)
                
                image[i, j] = [blue, green, red]  # BGR format
            else:
                # Dark background
                image[i, j] = [20, 30, 40]
    
    # Add some noise for realism
    noise = np.random.randint(-30, 30, image.shape, dtype=np.int16)
    image = np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    return image

def create_forest_image(width=256, height=256):
    """Create a synthetic forest image with green colors"""
    # Create base image
    image = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Create forest-like patterns with green colors
    for i in range(height):
        for j in range(width):
            # Create tree-like pattern
            tree_density = np.sin(j * 0.03) * np.cos(i * 0.02) + np.random.random() * 0.4
            
            if tree_density > 0.1:
                # Forest colors (various greens)
                red = int(tree_density * 80)
                green = min(255, int(100 + tree_density * 100))
                blue = int(tree_density * 60)
                
                image[i, j] = [blue, green, red]  # BGR format
            else:
                # Sky/background
                image[i, j] = [200, 180, 120]
    
    # Add some noise for realism
    noise = np.random.randint(-20, 20, image.shape, dtype=np.int16)
    image = np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    return image

def create_sample_dataset():
    """Create sample images for testing"""
    data_dir = Path("data")
    fire_dir = data_dir / "fire"
    no_fire_dir = data_dir / "no_fire"
    
    print("Creating sample images for testing...")
    
    # Create fire images
    for i in range(10):
        fire_image = create_fire_like_image()
        cv2.imwrite(str(fire_dir / f"fire_sample_{i+1}.jpg"), fire_image)
    
    # Create no-fire images
    for i in range(10):
        forest_image = create_forest_image()
        cv2.imwrite(str(no_fire_dir / f"forest_sample_{i+1}.jpg"), forest_image)
    
    print("Sample images created:")
    print(f"  Fire images: {len(list(fire_dir.glob('*.jpg')))}")
    print(f"  No-fire images: {len(list(no_fire_dir.glob('*.jpg')))}")
    
    # Create a preview of sample images
    fig, axes = plt.subplots(2, 4, figsize=(12, 6))
    
    # Show fire samples
    for i in range(4):
        fire_img = cv2.imread(str(fire_dir / f"fire_sample_{i+1}.jpg"))
        fire_img = cv2.cvtColor(fire_img, cv2.COLOR_BGR2RGB)
        axes[0, i].imshow(fire_img)
        axes[0, i].set_title(f'Fire Sample {i+1}')
        axes[0, i].axis('off')
    
    # Show no-fire samples
    for i in range(4):
        forest_img = cv2.imread(str(no_fire_dir / f"forest_sample_{i+1}.jpg"))
        forest_img = cv2.cvtColor(forest_img, cv2.COLOR_BGR2RGB)
        axes[1, i].imshow(forest_img)
        axes[1, i].set_title(f'Forest Sample {i+1}')
        axes[1, i].axis('off')
    
    plt.tight_layout()
    plt.savefig('sample_images_preview.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return True

if __name__ == "__main__":
    create_sample_dataset()

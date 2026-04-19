"""
Dataset Download Utility for Wildfire Detection
Downloads and prepares the Kaggle wildfire detection dataset
"""

import os
import zipfile
import pandas as pd
from pathlib import Path

def setup_kaggle_api():
    """
    Setup instructions for Kaggle API
    """
    print("=" * 60)
    print("KAGGLE API SETUP REQUIRED")
    print("=" * 60)
    print("1. Go to https://www.kaggle.com/account")
    print("2. Click 'Create New API Token' to download kaggle.json")
    print("3. Place kaggle.json in one of these locations:")
    print("   - Windows: C:\\Users\\<username>\\.kaggle\\kaggle.json")
    print("   - Linux/Mac: ~/.kaggle/kaggle.json")
    print("4. Run this script again")
    print("=" * 60)

def download_dataset():
    """
    Download the wildfire detection dataset from Kaggle
    """
    try:
        import kaggle
        
        # Create data directory
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        
        print("Downloading wildfire detection dataset...")
        
        # Download dataset
        kaggle.api.dataset_download_files(
            'brsdincer/wildfire-detection-image-data',
            path=str(data_dir),
            unzip=True
        )
        
        print("Dataset downloaded successfully!")
        
        # List downloaded files
        print("\nDataset structure:")
        for root, dirs, files in os.walk(data_dir):
            level = root.replace(str(data_dir), '').count(os.sep)
            indent = ' ' * 2 * level
            print(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 2 * (level + 1)
            for file in files[:5]:  # Show first 5 files
                print(f"{subindent}{file}")
            if len(files) > 5:
                print(f"{subindent}... and {len(files) - 5} more files")
        
        return True
        
    except ImportError:
        print("Kaggle library not installed. Installing...")
        os.system("pip install kaggle")
        return False
        
    except Exception as e:
        if "401" in str(e) or "Unauthorized" in str(e):
            setup_kaggle_api()
            return False
        else:
            print(f"Error downloading dataset: {e}")
            return False

def create_sample_data():
    """
    Create sample data structure for testing if Kaggle dataset is not available
    """
    print("Creating sample data structure for testing...")
    
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    
    # Create sample directories
    (data_dir / "fire").mkdir(exist_ok=True)
    (data_dir / "no_fire").mkdir(exist_ok=True)
    
    print("Sample data structure created!")
    print("Please manually add images to:")
    print(f"  - {data_dir / 'fire'} (for fire images)")
    print(f"  - {data_dir / 'no_fire'} (for non-fire images)")
    
    return True

if __name__ == "__main__":
    print("Forest Fire Detection Dataset Setup")
    print("=" * 40)
    
    if not download_dataset():
        print("\nKaggle download failed. You can:")
        print("1. Setup Kaggle API and run this script again")
        print("2. Manually download from: https://www.kaggle.com/datasets/brsdincer/wildfire-detection-image-data")
        print("3. Use sample data structure for testing")
        
        choice = input("\nCreate sample data structure? (y/n): ").lower()
        if choice == 'y':
            create_sample_data()

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data directories
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
TEST_DATA_DIR = os.path.join(BASE_DIR, "test_data")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEST_DATA_DIR, exist_ok=True)

# GEE Analysis Parameters
TIMEFRAME_YEARS = 1
# Threshold for anomaly (NDVI drop)
NDVI_DROP_THRESHOLD = -0.15 
# Google Cloud Project ID registered for Earth Engine
# (Replace with your actual project ID if you get an "EEException: Not signed up" error)
GEE_PROJECT_ID = "earth-engine-project-460321" 

# SAM Parameters
# vit_b uses approx 4-6GB VRAM, fits well in 8GB RTX 4060
SAM_MODEL_TYPE = "vit_b"
SAM_CHECKPOINT = os.path.join(DATA_DIR, "sam_vit_b_01ec64.pth")

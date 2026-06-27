import os
from dotenv import load_dotenv

load_dotenv()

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
# SAM 3 requires HF_TOKEN in the .env file
SAM_MODEL_TYPE = "sam3"
# SAM_TEXT_PROMPT = "forest, trees, vegetation"
SAM_TEXT_PROMPT = "deforested area, cleared land, barren ground, exposed soil, logging"

if not os.getenv("HF_TOKEN"):
    print("WARNING: HF_TOKEN is not set in your .env file or environment variables. SAM 3 requires a Hugging Face token.")

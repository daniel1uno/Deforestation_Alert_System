import os
import argparse
from config import DATA_DIR, OUTPUT_DIR
from gee_analyzer import initialize_gee, process_aoi
from sam_segmenter import segment_and_filter

def run_pipeline(geojson_path):
    print("--- Starting Deforestation Alert Pipeline ---")
    print(f"AOI: {geojson_path}")
    
    # 1. Initialize GEE
    initialize_gee()
    
    # 2. Run GEE Analysis
    filename_base = os.path.basename(geojson_path).replace('.geojson', '')
    output_rgb = os.path.join(DATA_DIR, f"{filename_base}_rgb.tif")
    output_anomaly = os.path.join(DATA_DIR, f"{filename_base}_anomaly.tif")
    
    process_aoi(geojson_path, output_rgb, output_anomaly)
    
    # 3. Run SAM Segmentation and Filtering
    output_geojson = os.path.join(OUTPUT_DIR, f"{filename_base}_deforestation_alerts.geojson")
    segment_and_filter(output_rgb, output_anomaly, output_geojson)
    
    print("--- Pipeline Completed ---")
    print(f"Results saved to: {output_geojson}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Deforestation Alert Pipeline")
    parser.add_argument("--aoi", type=str, required=True, help="Path to input GeoJSON defining the AOI")
    args = parser.parse_args()
    
    run_pipeline(args.aoi)

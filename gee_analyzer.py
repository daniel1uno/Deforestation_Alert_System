import ee
import geemap
import json
import datetime
from config import NDVI_DROP_THRESHOLD, GEE_PROJECT_ID

def initialize_gee():
    try:
        if GEE_PROJECT_ID:
            ee.Initialize(project=GEE_PROJECT_ID)
        else:
            ee.Initialize()
        print("GEE Initialized successfully.")
    except Exception as e:
        print(f"GEE Initialization failed: {e}")
        print("GEE Authentication required or project missing...")
        ee.Authenticate()
        if GEE_PROJECT_ID:
            ee.Initialize(project=GEE_PROJECT_ID)
        else:
            ee.Initialize()
        print("GEE Authenticated and Initialized.")

def process_aoi(geojson_path, output_rgb, output_anomaly):
    with open(geojson_path, 'r') as f:
        geojson = json.load(f)
    
    if geojson['type'] == 'FeatureCollection':
        coords = geojson['features'][0]['geometry']['coordinates']
    else:
        coords = geojson['geometry']['coordinates']
        
    aoi = ee.Geometry.Polygon(coords)
    
    # Dynamic dates: Current (last 1 year) vs Baseline (the year before)
    now = datetime.datetime.now()
    current_end = now.strftime('%Y-%m-%d')
    current_start = (now - datetime.timedelta(days=365)).strftime('%Y-%m-%d')
    
    baseline_end = current_start
    baseline_start = (now - datetime.timedelta(days=365*2)).strftime('%Y-%m-%d')
    
    print(f"Baseline period: {baseline_start} to {baseline_end}")
    print(f"Current period: {current_start} to {current_end}")
    
    s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
        .filterBounds(aoi) \
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
    
    def add_ndvi(image):
        ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
        return image.addBands(ndvi)
    
    s2 = s2.map(add_ndvi)
    
    baseline_median = s2.filterDate(baseline_start, baseline_end).select('NDVI').median().clip(aoi)
    current_median = s2.filterDate(current_start, current_end).median().clip(aoi)
    
    ndvi_diff = current_median.select('NDVI').subtract(baseline_median)
    
    anomaly_mask = ndvi_diff.lt(NDVI_DROP_THRESHOLD).rename('anomaly')
    
    rgb = current_median.select(['B4', 'B3', 'B2'])
    rgb_vis = rgb.visualize(min=0, max=3000)
    
    print(f"Exporting Sentinel-2 RGB composite to {output_rgb}...")
    geemap.ee_export_image(rgb_vis, filename=output_rgb, scale=10, region=aoi, file_per_band=False)
    
    print(f"Exporting Anomaly mask to {output_anomaly}...")
    geemap.ee_export_image(anomaly_mask, filename=output_anomaly, scale=10, region=aoi, file_per_band=False)
    
    return output_rgb, output_anomaly

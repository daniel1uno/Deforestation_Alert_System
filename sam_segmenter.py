import os
import rasterio
import numpy as np
import geopandas as gpd
from samgeo import SamGeo
from config import SAM_MODEL_TYPE, SAM_CHECKPOINT

def download_sam_checkpoint(checkpoint_path, model_type):
    if not os.path.exists(checkpoint_path):
        print(f"Downloading SAM checkpoint ({model_type}) to {checkpoint_path}...")
        import urllib.request
        url = "https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth"
        urllib.request.urlretrieve(url, checkpoint_path)
        print("Download complete.")

def segment_and_filter(rgb_path, anomaly_path, output_geojson):
    download_sam_checkpoint(SAM_CHECKPOINT, SAM_MODEL_TYPE)
    
    print("Initializing SAM model...")
    sam = SamGeo(
        model_type=SAM_MODEL_TYPE,
        checkpoint=SAM_CHECKPOINT,
        device="cuda"
    )
    
    temp_tiff = rgb_path.replace(".tif", "_masks.tif")
    temp_vector = rgb_path.replace(".tif", "_masks.gpkg")
    
    print(f"Generating SAM masks for {rgb_path}...")
    sam.generate(rgb_path, output=temp_tiff, foreground=True, unique=True)
    
    print(f"Converting masks to vector {temp_vector}...")
    sam.tiff_to_vector(temp_tiff, temp_vector)
    
    print("Filtering masks based on GEE anomalies...")
    masks_gdf = gpd.read_file(temp_vector)
    
    valid_polygons = []
    from rasterio.mask import mask
    
    with rasterio.open(anomaly_path) as src:
        for idx, row in masks_gdf.iterrows():
            geom = row['geometry']
            if geom is None or geom.is_empty:
                continue
            try:
                out_image, _ = mask(src, [geom], crop=True)
                total_pixels = out_image.size
                if total_pixels == 0:
                    continue
                
                anomalous_pixels = np.sum(out_image == 1)
                percent_anomaly = anomalous_pixels / total_pixels
                
                if percent_anomaly > 0.3:
                    valid_polygons.append(row)
            except Exception as e:
                pass
                
    if valid_polygons:
        final_gdf = gpd.GeoDataFrame(valid_polygons, crs=masks_gdf.crs)
        final_gdf.to_file(output_geojson, driver='GeoJSON')
        print(f"Saved {len(final_gdf)} deforestation polygons to {output_geojson}")
    else:
        print("No significant deforestation polygons found after filtering.")
        empty_gdf = gpd.GeoDataFrame(geometry=[], crs=masks_gdf.crs)
        empty_gdf.to_file(output_geojson, driver='GeoJSON')

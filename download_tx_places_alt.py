"""
Download Texas places from Census FTP and convert to GeoJSON
"""

import requests
import zipfile
import os
import subprocess

def download_tx_places():
    """
    Download TX places shapefile and convert to GeoJSON
    """
    print("Downloading Texas places shapefile from Census FTP...")
    
    # Census TIGER/Line 2023 Places for Texas
    url = "https://www2.census.gov/geo/tiger/TIGER2023/PLACE/tl_2023_48_place.zip"
    
    zip_file = 'data/tl_2023_48_place.zip'
    shp_file = 'data/tl_2023_48_place.shp'
    output_file = 'data/tx_places.geojson'
    
    os.makedirs('data', exist_ok=True)
    
    # Download
    print(f"Downloading from {url}...")
    response = requests.get(url, stream=True)
    
    if response.status_code == 200:
        with open(zip_file, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✓ Downloaded {os.path.getsize(zip_file) / (1024*1024):.2f} MB")
        
        # Extract
        print("Extracting...")
        with zipfile.ZipFile(zip_file, 'r') as zip_ref:
            zip_ref.extractall('data')
        
        print("✓ Extracted")
        
        # Try to convert using ogr2ogr if available, otherwise use geopandas
        try:
            print("Converting to GeoJSON using ogr2ogr...")
            subprocess.run([
                'ogr2ogr',
                '-f', 'GeoJSON',
                output_file,
                shp_file
            ], check=True)
            print(f"✓ Converted to {output_file}")
            
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("ogr2ogr not found, trying geopandas...")
            try:
                import geopandas as gpd
                gdf = gpd.read_file(shp_file)
                gdf.to_file(output_file, driver='GeoJSON')
                print(f"✓ Converted to {output_file}")
            except ImportError:
                print("✗ Neither ogr2ogr nor geopandas available")
                print("Please install: pip install geopandas")
                return False
        
        file_size_mb = os.path.getsize(output_file) / (1024 * 1024)
        print(f"  File size: {file_size_mb:.2f} MB")
        
        # Count features
        import json
        with open(output_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            print(f"  {len(data['features'])} places")
        
        # Cleanup
        os.remove(zip_file)
        for ext in ['.shp', '.shx', '.dbf', '.prj', '.cpg', '.xml']:
            try:
                os.remove(f'data/tl_2023_48_place{ext}')
            except:
                pass
        
        return True
    else:
        print(f"✗ Error: HTTP {response.status_code}")
        return False

if __name__ == '__main__':
    download_tx_places()

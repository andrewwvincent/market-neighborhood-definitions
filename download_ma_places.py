"""
Download Massachusetts place (city/town) boundaries from Census TIGER/Line files.
Places are incorporated cities, towns, and Census Designated Places (CDPs).
"""

import requests
import json
import os

def download_ma_places():
    """
    Download MA places from Census TIGER/Line API
    """
    print("Downloading Massachusetts places (cities/towns) from Census...")
    
    # Census TIGER/Line Web Map Service for Places
    # Using the 2023 TIGER/Line Shapefiles converted to GeoJSON
    base_url = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/8/query"
    
    params = {
        'where': "STATE='25'",  # Massachusetts FIPS code
        'outFields': '*',
        'returnGeometry': 'true',
        'f': 'geojson',
        'outSR': '4326'  # WGS84
    }
    
    print("Fetching data from Census TIGER/Line API...")
    response = requests.get(base_url, params=params)
    
    if response.status_code == 200:
        data = response.json()
        
        if 'features' in data:
            print(f"✓ Downloaded {len(data['features'])} places")
            
            # Save to file
            os.makedirs('data', exist_ok=True)
            output_file = 'data/ma_places.geojson'
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f)
            
            file_size_mb = os.path.getsize(output_file) / (1024 * 1024)
            print(f"✓ Saved to {output_file}")
            print(f"  File size: {file_size_mb:.2f} MB")
            
            # Print sample
            print("\nSample places:")
            for feature in data['features'][:10]:
                name = feature['properties'].get('NAME', 'Unknown')
                place_type = feature['properties'].get('LSAD', '')
                print(f"  - {name} ({place_type})")
            
            return True
        else:
            print("✗ No features found in response")
            return False
    else:
        print(f"✗ Error: HTTP {response.status_code}")
        print(response.text)
        return False

if __name__ == '__main__':
    success = download_ma_places()
    
    if not success:
        print("\nAlternative: You can manually download from:")
        print("https://www2.census.gov/geo/tiger/TIGER2023/PLACE/tl_2023_25_place.zip")
        print("Then convert to GeoJSON using ogr2ogr or mapshaper")

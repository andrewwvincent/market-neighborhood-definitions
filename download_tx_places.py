"""
Download Texas place (city/town) boundaries from Census TIGER/Line files.
"""

import requests
import json
import os

def download_tx_places():
    """
    Download TX places from Census TIGER/Line API
    """
    print("Downloading Texas places (cities/towns) from Census...")
    
    base_url = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/8/query"
    
    params = {
        'where': "STATE='48'",  # Texas FIPS code
        'outFields': '*',
        'returnGeometry': 'true',
        'f': 'geojson',
        'outSR': '4326'
    }
    
    print("Fetching data from Census TIGER/Line API...")
    response = requests.get(base_url, params=params)
    
    if response.status_code == 200:
        data = response.json()
        
        if 'features' in data:
            print(f"✓ Downloaded {len(data['features'])} places")
            
            os.makedirs('data', exist_ok=True)
            output_file = 'data/tx_places.geojson'
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f)
            
            file_size_mb = os.path.getsize(output_file) / (1024 * 1024)
            print(f"✓ Saved to {output_file}")
            print(f"  File size: {file_size_mb:.2f} MB")
            
            # Print sample
            print("\nSample places:")
            for feature in data['features'][:15]:
                name = feature['properties'].get('NAME', 'Unknown')
                print(f"  - {name}")
            
            return True
        else:
            print("✗ No features found in response")
            return False
    else:
        print(f"✗ Error: HTTP {response.status_code}")
        return False

if __name__ == '__main__':
    download_tx_places()

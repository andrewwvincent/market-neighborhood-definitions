import json
import os
from collections import defaultdict
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

print("Extracting Texas data...")

input_file = 'Block-Groups/blockgroups_acs_2019_2023.geojson'
output_dir = 'data'
os.makedirs(output_dir, exist_ok=True)

# Texas FIPS code is 48
TX_FIPS = '48'

# Load the full GeoJSON
print("Loading GeoJSON file (this may take a moment)...")
with open(input_file, 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total features in file: {len(data['features'])}")

# Filter for Texas block groups
tx_features = []
counties = defaultdict(list)

for feature in data['features']:
    props = feature['properties']
    geoid = props.get('GEOID', '')
    
    if geoid.startswith(TX_FIPS):
        tx_features.append(feature)
        
        # Extract county FIPS (first 5 characters)
        county_fips = geoid[0:5]
        counties[county_fips].append(feature)

print(f"Found {len(tx_features)} block groups in Texas")
print(f"Found {len(counties)} counties in Texas")

# Save TX block groups
tx_data = {
    'type': 'FeatureCollection',
    'features': tx_features
}

output_file = os.path.join(output_dir, 'tx_blockgroups.geojson')
print(f"Writing TX block groups to {output_file}...")
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(tx_data, f)

file_size_mb = os.path.getsize(output_file) / (1024 * 1024)
print(f"TX block groups file size: {file_size_mb:.2f} MB")

# Create county boundaries by dissolving block groups
print("\nCreating county boundaries...")

county_features = []
for county_fips, features in sorted(counties.items()):
    print(f"  Processing {county_fips}: {len(features)} block groups")
    
    try:
        geometries = []
        for feature in features:
            geom = shape(feature['geometry'])
            if geom.is_valid:
                geometries.append(geom)
        
        if not geometries:
            continue
        
        # Perform union to dissolve
        dissolved = unary_union(geometries)
        
        county_feature = {
            'type': 'Feature',
            'properties': {
                'GEOID': county_fips,
                'STATEFP': TX_FIPS,
                'COUNTYFP': county_fips[2:5],
                'NAME': 'County ' + county_fips[2:5],  # Will update with real names
                'BlockGroupCount': len(features)
            },
            'geometry': mapping(dissolved)
        }
        
        county_features.append(county_feature)
        
    except Exception as e:
        print(f"    Error dissolving county {county_fips}: {e}")
        continue

# Save counties
counties_data = {
    'type': 'FeatureCollection',
    'features': county_features
}

counties_file = os.path.join(output_dir, 'tx_counties.geojson')
print(f"\nWriting TX counties to {counties_file}...")
with open(counties_file, 'w', encoding='utf-8') as f:
    json.dump(counties_data, f)

counties_size_mb = os.path.getsize(counties_file) / (1024 * 1024)
print(f"TX counties file size: {counties_size_mb:.2f} MB")

print(f"\n✓ Done! Created {len(county_features)} counties")
print(f"  Top 10 counties by block group count:")
sorted_counties = sorted(county_features, key=lambda x: x['properties']['BlockGroupCount'], reverse=True)
for county in sorted_counties[:10]:
    print(f"    {county['properties']['GEOID']}: {county['properties']['BlockGroupCount']} block groups")

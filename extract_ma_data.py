import json
import os
from collections import defaultdict

print("Extracting Massachusetts data...")

input_file = 'Block-Groups/blockgroups_acs_2019_2023.geojson'
output_dir = 'data'
os.makedirs(output_dir, exist_ok=True)

# Massachusetts FIPS code is 25
MA_FIPS = '25'

# Load the full GeoJSON
print("Loading GeoJSON file (this may take a moment)...")
with open(input_file, 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total features in file: {len(data['features'])}")

# Filter for Massachusetts block groups
ma_features = []
counties = defaultdict(list)

for feature in data['features']:
    props = feature['properties']
    
    # Check if this is a Massachusetts block group
    # GEOID format: SSCCCTTTTTTBG where SS=state, CCC=county, TTTTTT=tract, BG=block group
    geoid = props.get('GEOID', '')
    
    if geoid.startswith(MA_FIPS):
        ma_features.append(feature)
        
        # Extract county FIPS (characters 2-5 of GEOID)
        county_fips = geoid[0:5]  # State + County
        counties[county_fips].append(feature)

print(f"Found {len(ma_features)} block groups in Massachusetts")
print(f"Found {len(counties)} counties in Massachusetts")

# Save MA block groups
ma_data = {
    'type': 'FeatureCollection',
    'features': ma_features
}

output_file = os.path.join(output_dir, 'ma_blockgroups.geojson')
print(f"Writing MA block groups to {output_file}...")
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(ma_data, f)

file_size_mb = os.path.getsize(output_file) / (1024 * 1024)
print(f"MA block groups file size: {file_size_mb:.2f} MB")

# Create county boundaries by dissolving block groups
# For each county, we'll create a MultiPolygon from all its block groups
print("\nCreating county boundaries...")

county_features = []
for county_fips, features in counties.items():
    # Get county name from first feature
    first_feature = features[0]
    county_name = first_feature['properties'].get('County', 'Unknown')
    
    # Collect all geometries for this county
    geometries = []
    total_population = 0
    
    for feature in features:
        geometries.append(feature['geometry'])
        # Sum up population if available
        pop = feature['properties'].get('Total_Population', 0)
        if pop:
            try:
                total_population += float(pop)
            except (ValueError, TypeError):
                pass
    
    # Create a feature for this county
    # Note: This creates a GeometryCollection, not a dissolved polygon
    # For true dissolved boundaries, you'd need shapely or similar
    county_feature = {
        'type': 'Feature',
        'properties': {
            'GEOID': county_fips,
            'NAME': county_name,
            'STATEFP': MA_FIPS,
            'COUNTYFP': county_fips[2:5],
            'BlockGroupCount': len(features),
            'TotalPopulation': int(total_population)
        },
        'geometry': {
            'type': 'GeometryCollection',
            'geometries': geometries
        }
    }
    
    county_features.append(county_feature)
    print(f"  {county_name} ({county_fips}): {len(features)} block groups, pop: {int(total_population):,}")

# Save counties
counties_data = {
    'type': 'FeatureCollection',
    'features': county_features
}

counties_file = os.path.join(output_dir, 'ma_counties.geojson')
print(f"\nWriting MA counties to {counties_file}...")
with open(counties_file, 'w', encoding='utf-8') as f:
    json.dump(counties_data, f)

counties_size_mb = os.path.getsize(counties_file) / (1024 * 1024)
print(f"MA counties file size: {counties_size_mb:.2f} MB")

print("\n✓ Done! Files created:")
print(f"  - {output_file}")
print(f"  - {counties_file}")

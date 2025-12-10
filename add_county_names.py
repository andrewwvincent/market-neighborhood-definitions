"""
Add proper county names to the dissolved counties GeoJSON
by looking up from the CSV file
"""

import json
import pandas as pd

# County FIPS to name mapping for Massachusetts
MA_COUNTIES = {
    '25001': 'Barnstable County',
    '25003': 'Berkshire County',
    '25005': 'Bristol County',
    '25007': 'Dukes County',
    '25009': 'Essex County',
    '25011': 'Franklin County',
    '25013': 'Hampden County',
    '25015': 'Hampshire County',
    '25017': 'Middlesex County',
    '25019': 'Nantucket County',
    '25021': 'Norfolk County',
    '25023': 'Plymouth County',
    '25025': 'Suffolk County',
    '25027': 'Worcester County'
}

print("Adding county names to dissolved counties...")

# Load the dissolved counties
with open('data/ma_counties_dissolved.geojson', 'r', encoding='utf-8') as f:
    counties = json.load(f)

print(f"Loaded {len(counties['features'])} counties")

# Update names
for feature in counties['features']:
    county_fips = feature['properties']['GEOID']
    county_name = MA_COUNTIES.get(county_fips, 'Unknown County')
    feature['properties']['NAME'] = county_name
    print(f"  {county_fips} -> {county_name}")

# Save updated file
output_file = 'data/ma_counties.geojson'
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(counties, f)

print(f"\n✓ Saved to {output_file}")

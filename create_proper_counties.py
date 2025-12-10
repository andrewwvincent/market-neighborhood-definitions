"""
Properly create county boundaries by dissolving block group geometries.
Uses shapely to perform geometric union operations.
"""

import json
import os
from collections import defaultdict
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

def extract_county_fips(geoid):
    """
    Extract county FIPS from GEOID
    GEOID structure: STATE(2) + COUNTY(3) + TRACT(6) + BLOCK_GROUP(1) = 12 digits
    County FIPS: STATE(2) + COUNTY(3) = 5 digits
    """
    if len(geoid) >= 5:
        return geoid[0:5]
    return None

def main():
    print("Creating proper county boundaries by dissolving block groups...")
    
    # Load MA block groups
    input_file = 'data/ma_blockgroups.geojson'
    print(f"Loading {input_file}...")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        block_groups = json.load(f)
    
    print(f"Loaded {len(block_groups['features'])} block groups")
    
    # Group by county
    counties = defaultdict(list)
    county_names = {}
    
    for feature in block_groups['features']:
        geoid = feature['properties'].get('GEOID', '')
        county_fips = extract_county_fips(geoid)
        
        if not county_fips:
            continue
        
        # Convert to shapely geometry
        try:
            geom = shape(feature['geometry'])
            if geom.is_valid:
                counties[county_fips].append(geom)
                
                # Store county name if available
                if county_fips not in county_names:
                    county_name = feature['properties'].get('County', 
                                  feature['properties'].get('NAMELSAD', 'Unknown'))
                    county_names[county_fips] = county_name
        except Exception as e:
            print(f"  Warning: Could not process geometry for {geoid}: {e}")
            continue
    
    print(f"\nFound {len(counties)} counties")
    print("Dissolving geometries for each county...")
    
    # Dissolve geometries for each county
    county_features = []
    
    for county_fips, geometries in sorted(counties.items()):
        print(f"  Processing {county_fips} ({county_names.get(county_fips, 'Unknown')}): {len(geometries)} block groups")
        
        try:
            # Perform union to dissolve all block groups into one county polygon
            dissolved = unary_union(geometries)
            
            # Create feature
            county_feature = {
                'type': 'Feature',
                'properties': {
                    'GEOID': county_fips,
                    'STATEFP': county_fips[0:2],
                    'COUNTYFP': county_fips[2:5],
                    'NAME': county_names.get(county_fips, 'Unknown'),
                    'BlockGroupCount': len(geometries)
                },
                'geometry': mapping(dissolved)
            }
            
            county_features.append(county_feature)
            print(f"    ✓ Dissolved into {dissolved.geom_type}")
            
        except Exception as e:
            print(f"    ✗ Error dissolving county {county_fips}: {e}")
            continue
    
    # Create GeoJSON
    counties_geojson = {
        'type': 'FeatureCollection',
        'features': county_features
    }
    
    # Save
    output_file = 'data/ma_counties_dissolved.geojson'
    print(f"\nSaving to {output_file}...")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(counties_geojson, f)
    
    file_size_mb = os.path.getsize(output_file) / (1024 * 1024)
    print(f"✓ Saved {len(county_features)} counties")
    print(f"  File size: {file_size_mb:.2f} MB")
    
    # Print summary
    print("\nCounty Summary:")
    for feature in county_features:
        props = feature['properties']
        print(f"  {props['GEOID']} - {props['NAME']}: {props['BlockGroupCount']} block groups")

if __name__ == '__main__':
    main()

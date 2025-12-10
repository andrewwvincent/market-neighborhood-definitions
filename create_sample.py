import json
import os

# Read the first 1000 lines of the GeoJSON to get a small sample
print("Reading GeoJSON file...")
input_file = 'Block-Groups/blockgroups_acs_2019_2023.geojson'
output_file = 'data/blockgroups_sample.geojson'

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Read and parse the GeoJSON
# For very large files, we'll read line by line and extract first N features
with open(input_file, 'r', encoding='utf-8') as f:
    # Read the entire file (this might take a moment)
    print("Loading GeoJSON data...")
    data = json.load(f)
    
    # Take only the first 100 features for testing
    print(f"Original features: {len(data['features'])}")
    sample_data = {
        'type': 'FeatureCollection',
        'features': data['features'][:100]
    }
    print(f"Sample features: {len(sample_data['features'])}")
    
    # Write the sample
    print(f"Writing sample to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as out:
        json.dump(sample_data, out)
    
    print("Done! Sample created successfully.")
    print(f"File size: {os.path.getsize(output_file) / 1024:.2f} KB")

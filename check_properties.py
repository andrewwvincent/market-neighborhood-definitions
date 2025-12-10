import json

with open('data/ma_blockgroups.geojson', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("Sample properties from first block group:")
props = data['features'][0]['properties']
for key in sorted(props.keys()):
    print(f"  {key}: {props[key]}")

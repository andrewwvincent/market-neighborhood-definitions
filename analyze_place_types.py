"""
Analyze place types in the data to understand the hierarchy
"""

import json
from collections import Counter

def analyze_places(state_code, state_name):
    print(f"\n{'='*60}")
    print(f"{state_name} Place Types Analysis")
    print(f"{'='*60}")
    
    filename = f'data/{state_code.lower()}_places.geojson'
    
    with open(filename, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Count by LSAD (Legal/Statistical Area Description)
    lsad_counter = Counter()
    classfp_counter = Counter()
    
    # Sample places by type
    samples_by_type = {}
    
    for feature in data['features']:
        props = feature['properties']
        lsad = props.get('LSAD', 'Unknown')
        classfp = props.get('CLASSFP', 'Unknown')
        name = props.get('NAME', 'Unknown')
        
        lsad_counter[lsad] += 1
        classfp_counter[classfp] += 1
        
        # Store samples
        if lsad not in samples_by_type:
            samples_by_type[lsad] = []
        if len(samples_by_type[lsad]) < 5:
            samples_by_type[lsad].append(name)
    
    print(f"\nTotal places: {len(data['features'])}")
    
    print(f"\nBy LSAD (Legal/Statistical Area Description):")
    for lsad, count in lsad_counter.most_common():
        print(f"  {lsad}: {count}")
        if lsad in samples_by_type:
            print(f"    Examples: {', '.join(samples_by_type[lsad][:3])}")
    
    print(f"\nBy CLASSFP (FIPS Class Code):")
    for classfp, count in classfp_counter.most_common():
        print(f"  {classfp}: {count}")
    
    # CLASSFP codes:
    # C1 = Active incorporated place
    # C2 = Active incorporated place that is also a county subdivision
    # C5 = Active incorporated place that is independent of any county
    # C7 = Inactive or nonfunctioning incorporated place
    # U1 = Census designated place with an official federally recognized name
    # U2 = Census designated place without an official federally recognized name
    
    print(f"\nCLASSFP Code Meanings:")
    print(f"  C1 = Incorporated place (city/town)")
    print(f"  C2 = Incorporated place + county subdivision")
    print(f"  C5 = Independent city (not in any county)")
    print(f"  C7 = Inactive incorporated place")
    print(f"  U1 = Census Designated Place (CDP) - official name")
    print(f"  U2 = Census Designated Place (CDP) - unofficial name")

# Analyze both states
analyze_places('MA', 'Massachusetts')
analyze_places('TX', 'Texas')

print(f"\n{'='*60}")
print("RECOMMENDATION:")
print(f"{'='*60}")
print("Split into two layers:")
print("  1. Cities/Towns (CLASSFP = C1, C2, C5) - Incorporated places")
print("  2. CDPs (CLASSFP = U1, U2) - Census Designated Places")
print("\nIncorporated places are official municipalities.")
print("CDPs are statistical areas that look like cities but aren't incorporated.")

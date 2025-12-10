"""
Analyze place sizes to determine good thresholds for categorization
"""

import json
from shapely.geometry import shape

def analyze_place_sizes(state_code, state_name):
    print(f"\n{'='*60}")
    print(f"{state_name} Place Size Analysis")
    print(f"{'='*60}")
    
    filename = f'data/{state_code.lower()}_places.geojson'
    
    with open(filename, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Calculate areas
    places_with_area = []
    
    for feature in data['features']:
        props = feature['properties']
        name = props.get('NAME', 'Unknown')
        
        # Calculate area in square kilometers
        try:
            geom = shape(feature['geometry'])
            # Area is in square degrees, approximate conversion
            # At mid-latitudes, 1 degree ≈ 111 km
            area_sq_km = geom.area * 111 * 111
            places_with_area.append({
                'name': name,
                'area': area_sq_km,
                'classfp': props.get('CLASSFP', 'Unknown')
            })
        except:
            pass
    
    # Sort by area
    places_with_area.sort(key=lambda x: x['area'], reverse=True)
    
    print(f"\nTotal places analyzed: {len(places_with_area)}")
    
    print(f"\n10 Largest Places:")
    for i, place in enumerate(places_with_area[:10], 1):
        print(f"  {i}. {place['name']}: {place['area']:.1f} sq km")
    
    print(f"\n10 Smallest Places:")
    for i, place in enumerate(places_with_area[-10:], 1):
        print(f"  {i}. {place['name']}: {place['area']:.4f} sq km")
    
    # Calculate percentiles
    areas = [p['area'] for p in places_with_area]
    areas.sort()
    
    p25 = areas[len(areas) // 4]
    p50 = areas[len(areas) // 2]
    p75 = areas[len(areas) * 3 // 4]
    
    print(f"\nArea Distribution:")
    print(f"  25th percentile: {p25:.2f} sq km")
    print(f"  50th percentile (median): {p50:.2f} sq km")
    print(f"  75th percentile: {p75:.2f} sq km")
    print(f"  Max: {areas[-1]:.1f} sq km")
    
    # Suggest thresholds
    print(f"\nSuggested Categorization:")
    print(f"  Small: < {p50:.1f} sq km")
    print(f"  Medium: {p50:.1f} - {p75*2:.1f} sq km")
    print(f"  Large: > {p75*2:.1f} sq km")
    
    # Count by category
    small = sum(1 for a in areas if a < p50)
    medium = sum(1 for a in areas if p50 <= a < p75*2)
    large = sum(1 for a in areas if a >= p75*2)
    
    print(f"\nCounts by category:")
    print(f"  Small: {small}")
    print(f"  Medium: {medium}")
    print(f"  Large: {large}")

# Analyze both states
analyze_place_sizes('MA', 'Massachusetts')
analyze_place_sizes('TX', 'Texas')

print(f"\n{'='*60}")
print("RECOMMENDATION:")
print(f"{'='*60}")
print("Split places into 3 layers by size:")
print("  1. Large Places - Major cities (e.g., Dallas, Houston, Boston)")
print("  2. Medium Places - Mid-size towns")
print("  3. Small Places - Small towns and neighborhoods")
print("\nThis allows you to toggle large cities separately from small areas.")

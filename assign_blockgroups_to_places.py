"""
Assign block groups to places using hierarchical spatial assignment.

Strategy:
1. Assign to Large places first (>200 sq km)
2. Then assign to Medium places (75-200 sq km)
3. Finally assign to Small places (<75 sq km)
4. For conflicts, assign to the place with the largest overlap area

This ensures major cities get priority, and border conflicts are resolved
by which place contains the most of the block group's area.
"""

import json
import os
from shapely.geometry import shape, Point
from shapely.ops import unary_union
from collections import defaultdict

# Universal thresholds
PLACE_THRESHOLDS = {
    'medium': 75,
    'large': 200
}

def calculate_polygon_area(coords):
    """Calculate area in sq km (rough approximation)"""
    if not coords or len(coords) < 3:
        return 0
    
    area = 0
    for i in range(len(coords) - 1):
        x1, y1 = coords[i]
        x2, y2 = coords[i + 1]
        area += (x1 * y2) - (x2 * y1)
    area = abs(area / 2)
    
    # Convert to sq km
    return area * 111 * 111

def categorize_places_by_size(places_data):
    """Categorize places into large, medium, small"""
    large = []
    medium = []
    small = []
    
    for feature in places_data['features']:
        name = feature['properties'].get('NAME', '')
        if 'county subdivisions not defined' in name.lower():
            continue
        
        geom = feature['geometry']
        area = 0
        
        try:
            if geom['type'] == 'Polygon':
                area = calculate_polygon_area(geom['coordinates'][0])
            elif geom['type'] == 'MultiPolygon':
                for poly in geom['coordinates']:
                    area += calculate_polygon_area(poly[0])
        except:
            pass
        
        if area > PLACE_THRESHOLDS['large']:
            large.append(feature)
        elif area > PLACE_THRESHOLDS['medium']:
            medium.append(feature)
        else:
            small.append(feature)
    
    return large, medium, small

def assign_blockgroups_to_places(state_code, state_name):
    """Assign block groups to places hierarchically"""
    
    print(f"\n{'='*60}")
    print(f"Assigning Block Groups to Places: {state_name}")
    print(f"{'='*60}")
    
    # Load data
    bg_file = f'data/{state_code.lower()}_blockgroups.geojson'
    places_file = f'data/{state_code.lower()}_places.geojson'
    
    print(f"Loading {bg_file}...")
    with open(bg_file, 'r', encoding='utf-8') as f:
        bg_data = json.load(f)
    
    print(f"Loading {places_file}...")
    with open(places_file, 'r', encoding='utf-8') as f:
        places_data = json.load(f)
    
    # Categorize places
    print("\nCategorizing places by size...")
    large_places, medium_places, small_places = categorize_places_by_size(places_data)
    
    print(f"  Large places: {len(large_places)}")
    print(f"  Medium places: {len(medium_places)}")
    print(f"  Small places: {len(small_places)}")
    
    # Convert to shapely geometries
    print("\nConverting geometries...")
    place_geometries = {}
    
    for category_name, places in [('large', large_places), ('medium', medium_places), ('small', small_places)]:
        for place in places:
            place_id = place['properties']['GEOID']
            place_name = place['properties']['NAME']
            place_geom = shape(place['geometry'])
            place_geometries[place_id] = {
                'name': place_name,
                'geometry': place_geom,
                'category': category_name,
                'blockgroups': []
            }
    
    # Assignment tracking
    assignments = {}  # bg_geoid -> place_geoid
    unassigned = []
    
    print(f"\nAssigning {len(bg_data['features'])} block groups...")
    
    # Process each block group
    for i, bg_feature in enumerate(bg_data['features']):
        if i % 1000 == 0:
            print(f"  Processed {i}/{len(bg_data['features'])} block groups...")
        
        bg_geoid = bg_feature['properties']['GEOID']
        bg_geom = shape(bg_feature['geometry'])
        bg_centroid = bg_geom.centroid
        
        # Find all overlapping places
        overlaps = []
        bg_area = bg_geom.area
        
        # Minimum threshold: 2% of block group's area must be inside the place
        MIN_OVERLAP_PCT = 0.02
        
        # Check in priority order: large -> medium -> small
        for place_id, place_info in place_geometries.items():
            try:
                if place_info['geometry'].intersects(bg_geom):
                    # Calculate overlap area
                    intersection = place_info['geometry'].intersection(bg_geom)
                    overlap_area = intersection.area
                    
                    # Calculate percentage of block group that's inside this place
                    overlap_pct = overlap_area / bg_area if bg_area > 0 else 0
                    
                    # Only consider if at least 2% of the block group is inside
                    if overlap_pct >= MIN_OVERLAP_PCT:
                        overlaps.append({
                            'place_id': place_id,
                            'place_name': place_info['name'],
                            'category': place_info['category'],
                            'overlap_area': overlap_area,
                            'overlap_pct': overlap_pct
                        })
            except Exception as e:
                # Skip invalid geometries
                pass
        
        # Assign to place with largest overlap
        if overlaps:
            # Sort by category priority (large > medium > small), then by overlap area
            category_priority = {'large': 0, 'medium': 1, 'small': 2}
            overlaps.sort(key=lambda x: (category_priority[x['category']], -x['overlap_area']))
            
            best_match = overlaps[0]
            assignments[bg_geoid] = best_match['place_id']
            place_geometries[best_match['place_id']]['blockgroups'].append(bg_geoid)
        else:
            unassigned.append(bg_geoid)
    
    print(f"\n✓ Assignment complete!")
    print(f"  Assigned: {len(assignments)}")
    print(f"  Unassigned: {len(unassigned)}")
    
    # Statistics by place category
    stats = defaultdict(lambda: {'places': 0, 'blockgroups': 0})
    
    for place_id, place_info in place_geometries.items():
        if place_info['blockgroups']:
            category = place_info['category']
            stats[category]['places'] += 1
            stats[category]['blockgroups'] += len(place_info['blockgroups'])
    
    print(f"\nAssignment Statistics:")
    for category in ['large', 'medium', 'small']:
        print(f"  {category.capitalize()}: {stats[category]['places']} places, {stats[category]['blockgroups']} block groups")
    
    # Create dissolved boundaries for each place's assigned block groups
    print("\nCreating dissolved boundaries for assigned block groups...")
    
    dissolved_boundaries = {}
    
    for place_id, place_info in place_geometries.items():
        if not place_info['blockgroups']:
            continue
        
        # Get geometries of all assigned block groups
        bg_geoms = []
        for bg_feature in bg_data['features']:
            if bg_feature['properties']['GEOID'] in place_info['blockgroups']:
                bg_geoms.append(shape(bg_feature['geometry']))
        
        if bg_geoms:
            # Dissolve into single boundary
            dissolved = unary_union(bg_geoms)
            
            # Convert back to GeoJSON
            dissolved_boundaries[place_id] = {
                'type': 'Feature',
                'properties': {
                    'place_id': place_id,
                    'place_name': place_info['name'],
                    'category': place_info['category'],
                    'blockgroup_count': len(place_info['blockgroups'])
                },
                'geometry': dissolved.__geo_interface__
            }
    
    print(f"✓ Created {len(dissolved_boundaries)} dissolved boundaries")
    
    # Save assignments
    output_file = f'data/{state_code.lower()}_bg_place_assignments.json'
    
    assignment_data = {
        'state': state_name,
        'state_code': state_code,
        'total_blockgroups': len(bg_data['features']),
        'assigned': len(assignments),
        'unassigned': len(unassigned),
        'assignments': assignments,  # bg_geoid -> place_geoid
        'place_summary': {
            place_id: {
                'name': info['name'],
                'category': info['category'],
                'blockgroup_count': len(info['blockgroups']),
                'blockgroups': info['blockgroups']
            }
            for place_id, info in place_geometries.items()
            if info['blockgroups']
        },
        'dissolved_boundaries': dissolved_boundaries  # Dissolved perimeter for each place
    }
    
    print(f"\nSaving to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(assignment_data, f, indent=2)
    
    print(f"✓ Saved!")
    
    # Show top 10 places by block group count
    place_counts = [(info['name'], info['category'], len(info['blockgroups'])) 
                    for info in place_geometries.values() if info['blockgroups']]
    place_counts.sort(key=lambda x: x[2], reverse=True)
    
    print(f"\nTop 10 places by block group count:")
    for i, (name, category, count) in enumerate(place_counts[:10], 1):
        print(f"  {i}. {name} ({category}): {count} block groups")
    
    return assignment_data

if __name__ == '__main__':
    # Run for both states
    assign_blockgroups_to_places('MA', 'Massachusetts')
    assign_blockgroups_to_places('TX', 'Texas')

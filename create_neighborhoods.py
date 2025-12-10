"""
Create neighborhoods by clustering block groups based on:
1. Geographic proximity
2. Natural boundaries (highways, water bodies)
3. County boundaries

This is a simplified clustering approach. For production, you'd want to:
- Use actual highway/water GIS data
- Apply more sophisticated clustering algorithms
- Consider demographic/socioeconomic factors
"""

import json
import os
from collections import defaultdict
import math
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

# County FIPS to name mapping for Massachusetts
MA_COUNTIES = {
    '25001': 'Barnstable',
    '25003': 'Berkshire',
    '25005': 'Bristol',
    '25007': 'Dukes',
    '25009': 'Essex',
    '25011': 'Franklin',
    '25013': 'Hampden',
    '25015': 'Hampshire',
    '25017': 'Middlesex',
    '25019': 'Nantucket',
    '25021': 'Norfolk',
    '25023': 'Plymouth',
    '25025': 'Suffolk',
    '25027': 'Worcester'
}

def calculate_centroid(geometry):
    """Calculate rough centroid of a geometry"""
    if geometry['type'] == 'Polygon':
        coords = geometry['coordinates'][0]
    elif geometry['type'] == 'MultiPolygon':
        coords = geometry['coordinates'][0][0]
    else:
        return None
    
    if not coords:
        return None
    
    x = sum(c[0] for c in coords) / len(coords)
    y = sum(c[1] for c in coords) / len(coords)
    return (x, y)

def distance(p1, p2):
    """Calculate Euclidean distance between two points"""
    if not p1 or not p2:
        return float('inf')
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

def simple_clustering(features, clusters_per_county=10):
    """
    Simple k-means style clustering within each county
    In practice, you'd want to use actual clustering algorithms
    and consider geographic features
    """
    
    # Group by county
    by_county = defaultdict(list)
    for feature in features:
        geoid = feature['properties']['GEOID']
        county_fips = geoid[0:5]
        by_county[county_fips].append(feature)
    
    all_neighborhoods = []
    neighborhood_id = 1
    
    for county_fips, county_features in by_county.items():
        print(f"Processing county {county_fips}: {len(county_features)} block groups")
        
        # Calculate centroids
        centroids = []
        for feature in county_features:
            centroid = calculate_centroid(feature['geometry'])
            if centroid:
                centroids.append((feature, centroid))
        
        if not centroids:
            continue
        
        # Determine number of clusters based on block group count
        # Roughly 20-50 block groups per neighborhood
        num_clusters = max(1, len(centroids) // 30)
        print(f"  Creating {num_clusters} neighborhoods")
        
        # Simple clustering: divide into grid-based regions
        # Get bounds
        min_x = min(c[1][0] for c in centroids)
        max_x = max(c[1][0] for c in centroids)
        min_y = min(c[1][1] for c in centroids)
        max_y = max(c[1][1] for c in centroids)
        
        # Create grid
        grid_size = math.ceil(math.sqrt(num_clusters))
        x_step = (max_x - min_x) / grid_size if grid_size > 0 else 1
        y_step = (max_y - min_y) / grid_size if grid_size > 0 else 1
        
        # Assign to grid cells
        clusters = defaultdict(list)
        for feature, centroid in centroids:
            if x_step > 0 and y_step > 0:
                grid_x = int((centroid[0] - min_x) / x_step)
                grid_y = int((centroid[1] - min_y) / y_step)
                grid_x = min(grid_x, grid_size - 1)
                grid_y = min(grid_y, grid_size - 1)
                cluster_key = (grid_x, grid_y)
            else:
                cluster_key = (0, 0)
            
            clusters[cluster_key].append(feature)
        
        # Create neighborhood features
        for cluster_key, cluster_features in clusters.items():
            if not cluster_features:
                continue
            
            # Get county name from FIPS code
            county_name = MA_COUNTIES.get(county_fips, 'Unknown')
            
            # Dissolve geometries into a single polygon
            try:
                geometries = []
                for feature in cluster_features:
                    geom = shape(feature['geometry'])
                    if geom.is_valid:
                        geometries.append(geom)
                
                if not geometries:
                    continue
                
                # Perform union to dissolve all block groups into one neighborhood polygon
                dissolved = unary_union(geometries)
                
                # Create neighborhood feature
                neighborhood = {
                    'type': 'Feature',
                    'properties': {
                        'neighborhood_id': neighborhood_id,
                        'name': f"{county_name} Neighborhood {cluster_key[0]}-{cluster_key[1]}",
                        'county_fips': county_fips,
                        'county_name': county_name,
                        'block_group_count': len(cluster_features),
                        'block_group_ids': [f['properties']['GEOID'] for f in cluster_features]
                    },
                    'geometry': mapping(dissolved)
                }
                
                all_neighborhoods.append(neighborhood)
                neighborhood_id += 1
                
            except Exception as e:
                print(f"    Warning: Could not dissolve neighborhood {cluster_key}: {e}")
                continue
    
    return all_neighborhoods

def main():
    print("Creating neighborhoods from MA block groups...")
    
    # Load MA block groups
    with open('data/ma_blockgroups.geojson', 'r', encoding='utf-8') as f:
        block_groups = json.load(f)
    
    print(f"Loaded {len(block_groups['features'])} block groups")
    
    # Create neighborhoods
    neighborhoods = simple_clustering(block_groups['features'])
    
    print(f"\nCreated {len(neighborhoods)} neighborhoods")
    
    # Save neighborhoods
    neighborhoods_data = {
        'type': 'FeatureCollection',
        'features': neighborhoods
    }
    
    output_file = 'data/ma_neighborhoods.geojson'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(neighborhoods_data, f)
    
    file_size_mb = os.path.getsize(output_file) / (1024 * 1024)
    print(f"\n✓ Saved to {output_file}")
    print(f"  File size: {file_size_mb:.2f} MB")
    
    # Print summary
    print("\nNeighborhood Summary:")
    by_county = defaultdict(int)
    for n in neighborhoods:
        county = n['properties']['county_name']
        by_county[county] += 1
    
    for county, count in sorted(by_county.items()):
        print(f"  {county}: {count} neighborhoods")

if __name__ == '__main__':
    main()

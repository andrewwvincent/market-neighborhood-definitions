# Massachusetts Data Summary

## Data Files Created

### 1. Block Groups (`data/ma_blockgroups.geojson`)
- **Count**: 5,109 block groups
- **Size**: 7.56 MB
- **Source**: Filtered from national Census data (FIPS code 25)
- **Coverage**: All of Massachusetts

### 2. Counties (`data/ma_counties.geojson`)
- **Count**: 14 counties
- **Size**: 2.51 MB
- **Derived from**: Block groups (aggregated by county FIPS)
- **Properties**: GEOID, County Name, Block Group Count

**Massachusetts Counties:**
1. 25001 - 195 block groups
2. 25003 - 135 block groups
3. 25005 - 401 block groups
4. 25007 - 20 block groups
5. 25009 - 565 block groups
6. 25011 - 62 block groups
7. 25013 - 336 block groups
8. 25015 - 108 block groups
9. 25017 - 1,176 block groups (largest - likely Suffolk/Boston area)
10. 25019 - 11 block groups
11. 25021 - 505 block groups
12. 25023 - 344 block groups
13. 25025 - 680 block groups
14. 25027 - 571 block groups

### 3. Neighborhoods (`data/ma_neighborhoods.geojson`)
- **Count**: 172 neighborhoods
- **Size**: 2.63 MB
- **Method**: Grid-based clustering within counties
- **Average**: ~30 block groups per neighborhood
- **Properties**: Neighborhood ID, Name, County, Block Group Count, Block Group IDs

**Neighborhood Distribution by County:**
- County 25017: 39 neighborhoods (Boston area)
- County 25025: 22 neighborhoods
- County 25027: 19 neighborhoods
- County 25009: 18 neighborhoods
- County 25021: 16 neighborhoods
- County 25005: 13 neighborhoods
- County 25023: 11 neighborhoods
- County 25013: 11 neighborhoods
- County 25001: 6 neighborhoods
- County 25003: 4 neighborhoods
- County 25015: 3 neighborhoods
- County 25011: 2 neighborhoods
- County 25019: 1 neighborhood
- County 25007: 1 neighborhood

## Clustering Algorithm

The neighborhoods were created using a simple grid-based clustering approach:

1. **Group by County**: Block groups are first grouped by their county FIPS code
2. **Calculate Centroids**: Each block group's geographic center is computed
3. **Grid Division**: The county is divided into a grid based on the number of block groups
   - Target: ~30 block groups per neighborhood
   - Grid size: sqrt(num_neighborhoods)
4. **Assignment**: Block groups are assigned to grid cells based on their centroid location

### Limitations of Current Approach

This is a **simplified clustering** for initial visualization. For production use, consider:

- **Natural Boundaries**: Incorporate highways, rivers, and water bodies as boundaries
- **Demographic Factors**: Consider population density, income, housing characteristics
- **Administrative Boundaries**: Respect city/town boundaries
- **Transportation Networks**: Use road networks to define connectivity
- **Named Neighborhoods**: Match to actual neighborhood names where possible

### Suggested Improvements

1. **Use OSM Data**: Download highway and water feature data from OpenStreetMap
2. **Shapely Library**: Use for proper polygon operations (union, intersection, buffer)
3. **Scikit-learn**: Apply DBSCAN or hierarchical clustering with geographic constraints
4. **NetworkX**: Build connectivity graphs based on road networks
5. **Manual Refinement**: Allow users to draw/edit neighborhood boundaries in the UI

## Map Interface

### Available Layers

1. **Block Groups** (Blue) - Base geographic unit
2. **Counties** (Purple) - Administrative boundaries
3. **Neighborhoods** (Green) - Auto-generated clusters
4. **Markets** (Orange) - To be defined

### Controls

- Toggle visibility for each layer
- Adjust opacity (0-100%)
- Change fill colors
- Click features for details

## Next Steps

1. **Refine Neighborhoods**: Improve clustering algorithm with actual geographic features
2. **Define Markets**: Create larger market areas (metro regions, cities)
3. **Assignment Interface**: Build UI to manually assign/reassign block groups
4. **Data Export**: Add functionality to export assignments
5. **Persistence**: Save assignments to database or local storage
6. **Analytics**: Add summary statistics and visualizations

## Scripts

- `extract_ma_data.py` - Extracts MA data from national dataset
- `create_neighborhoods.py` - Generates neighborhood clusters
- `create_sample.py` - Creates small sample for testing

## Usage

```bash
# Extract MA data
python extract_ma_data.py

# Generate neighborhoods
python create_neighborhoods.py

# Start web server
python -m http.server 8000

# Open browser to http://localhost:8000
```

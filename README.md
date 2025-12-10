# Market and Neighborhood Definitions

An interactive web mapping tool for visualizing and analyzing Census block groups, places (cities/towns), and market areas across U.S. states. Currently supports Massachusetts and Texas with infrastructure for all 50 states.

## Features

### Interactive Map Visualization
- **Block Groups**: Census block groups with demographic data
- **Places by Size**: Automatically categorized into Large (>200 sq km), Medium (75-200 sq km), and Small (<75 sq km)
- **Counties (Markets)**: County boundaries serving as market areas
- **Block Group Assignments**: Spatial assignment of block groups to places with dissolved perimeter visualization

### Smart Assignment Algorithm
- **Hierarchical Priority**: Large places → Medium places → Small places
- **Area Threshold**: Requires 2% minimum overlap to avoid perimeter issues
- **Conflict Resolution**: Assigns to place with largest overlap area
- **Dissolved Boundaries**: Creates clean perimeter borders for each place

### Visualization Controls
- Toggle layers on/off
- Adjust opacity and colors
- "Show Block Groups" feature displays:
  - Thin dark interior borders showing individual block groups
  - Thick colored perimeter border around dissolved boundaries
- Interactive popups with detailed information

## Live Demo

Open `index.html` in a web browser with a local server:

```bash
# Python 3
python -m http.server 8000

# Python 2
python -m SimpleHTTPServer 8000

# Node.js
npx http-server
```

Then navigate to `http://localhost:8000`

## Data

### Included States
- **Massachusetts**: 5,109 block groups, 14 counties, 351 places
- **Texas**: 18,626 block groups, 254 counties, 1,863 places

### Place Size Distribution

**Universal Thresholds** (all states):
- Small: < 75 sq km
- Medium: 75-200 sq km
- Large: > 200 sq km

**Massachusetts**:
- Large: 12 places (732 block groups) - e.g., Boston (590 BGs)
- Medium: 171 places (2,104 block groups) - e.g., Worcester, Springfield
- Small: 162 places (2,273 block groups) - e.g., Cambridge, Somerville

**Texas**:
- Large: 32 places (8,909 block groups) - e.g., Houston (2,286 BGs), Dallas (914 BGs)
- Medium: 83 places (3,295 block groups)
- Small: 1,129 places (4,247 block groups)

### Assignment Results

**Massachusetts**: 100% assigned (5,109 / 5,109 block groups)
**Texas**: 88% assigned (16,451 / 18,626 block groups, 2,175 unassigned rural areas)

## Project Structure

```
├── index.html                          # Main web interface
├── app.js                              # Map logic and layer management
├── states-config.js                    # State-specific configuration
├── data/
│   ├── ma_blockgroups.geojson         # MA block groups
│   ├── ma_counties.geojson            # MA counties
│   ├── ma_places.geojson              # MA places
│   ├── ma_bg_place_assignments.json   # MA assignments with dissolved boundaries
│   ├── tx_blockgroups.geojson         # TX block groups
│   ├── tx_counties.geojson            # TX counties
│   ├── tx_places.geojson              # TX places
│   └── tx_bg_place_assignments.json   # TX assignments with dissolved boundaries
├── extract_ma_data.py                  # Extract MA data from source
├── extract_tx_data.py                  # Extract TX data from source
├── assign_blockgroups_to_places.py     # Run assignment algorithm
├── PLACE_SIZE_CRITERIA.md              # Documentation on size classification
├── ADDING_STATES.md                    # Guide for adding new states
└── DATA_SUMMARY.md                     # Data statistics and summaries
```

## Adding New States

See [ADDING_STATES.md](ADDING_STATES.md) for detailed instructions.

Quick steps:
1. Download Census TIGER/Line data for the state
2. Run extraction scripts to create state-specific GeoJSON files
3. Run assignment algorithm
4. Add state configuration to `states-config.js`
5. Update state selector in `index.html`

## Technical Details

### Data Sources
- **Block Groups**: Census TIGER/Line Shapefiles (2020)
- **Places**: Census TIGER/Line Shapefiles (2023)
- **Counties**: Derived from block group GEOIDs

### Technologies
- **Leaflet.js**: Interactive mapping
- **Python**: Data processing (Shapely, GeoPandas)
- **Vanilla JavaScript**: No build process required
- **Static HTML/CSS**: Simple deployment

### Assignment Algorithm

```python
# Pseudocode
for each block_group:
    overlaps = []
    for each place:
        if place.intersects(block_group):
            overlap_area = place.intersection(block_group).area
            overlap_pct = overlap_area / block_group.area
            
            if overlap_pct >= 0.02:  # 2% threshold
                overlaps.append((place, overlap_area, category))
    
    # Sort by category priority (large > medium > small), then by area
    overlaps.sort(key=lambda x: (category_priority[x.category], -x.overlap_area))
    
    # Assign to best match
    if overlaps:
        assign(block_group, overlaps[0].place)
```

### Dissolved Boundaries

For visualization, block groups assigned to each place are dissolved into a single perimeter using `shapely.ops.unary_union`. This creates clean boundaries without internal borders.

## Use Cases

### Urban Analysis
- Identify major cities that need neighborhood-level subdivision
- Analyze block group distribution within cities
- Compare place sizes across states

### Market Definition
- Define markets at county level
- Understand sub-market structure (large/medium/small places)
- Visualize market boundaries

### Geographic Hierarchy
- Block Groups (smallest) → Places → Counties (Markets)
- Clear visual distinction between hierarchy levels
- Interactive exploration of relationships

## Future Enhancements

- [ ] Add all 50 states
- [ ] Neighborhood subdivision for large places
- [ ] Population and demographic overlays
- [ ] Export functionality for assignments
- [ ] Custom threshold configuration via UI
- [ ] Search functionality for places
- [ ] Distance/proximity analysis

## License

MIT License - See LICENSE file for details

## Credits

Data from U.S. Census Bureau TIGER/Line Shapefiles

# Place Size Classification Criteria

## Overview

Places (cities, towns, and Census Designated Places) are automatically categorized into three size classes based on their geographic area. This allows users to toggle large cities separately from small towns, reducing visual clutter and enabling focused analysis.

**Key Goal**: Identify truly large places that need neighborhood subdivision, not to create equal distributions.

## Universal Thresholds

**All states use the same thresholds:**
- **Small Places**: < 75 sq km
- **Medium Places**: 75 - 200 sq km
- **Large Places**: > 200 sq km

### Rationale

Based on Massachusetts analysis which showed reasonable categories:
- **75 sq km** ≈ 8.5km × 8.5km - A substantial town/city that's walkable but significant
- **200 sq km** ≈ 14km × 14km - A major city that clearly needs neighborhood subdivision

These thresholds identify places that are **truly large** rather than creating artificial equal distributions.

## Methodology

### Area Calculation

1. **Source**: Geographic boundaries from Census TIGER/Line shapefiles
2. **Measurement**: Area calculated from polygon coordinates
3. **Units**: Square kilometers (sq km)
4. **Method**: Shoelace formula applied to polygon coordinates, converted from square degrees to square kilometers using the approximation that 1 degree ≈ 111 km at mid-latitudes

### Design Philosophy

The thresholds are **intentionally high** to ensure:
1. Only genuinely large cities appear in "Large Places"
2. These are cities that clearly need neighborhood-level subdivision
3. Small places can include everything from tiny enclaves to mid-size cities
4. The focus is on identifying complexity, not equal distribution

## Examples by State

### Texas

**Distribution with universal thresholds:**
- Total places: 1,863
- Small: ~1,600 places (86%)
- Medium: ~220 places (12%)
- Large: ~40 places (2%)

**Examples:**
- **Large (>200 sq km)**: Houston (2,000 sq km), Dallas (1,179 sq km), San Antonio (1,498 sq km), Fort Worth (1,101 sq km), Austin (996 sq km), El Paso, Corpus Christi, Arlington, Plano
- **Medium (75-200 sq km)**: Irving, Garland, Lubbock, Amarillo, Grand Prairie
- **Small (<75 sq km)**: Highland Park (3.8 sq km), University Park (3.9 sq km), Southlake (6.4 sq km), most Texas cities and towns

### Massachusetts

**Distribution with universal thresholds:**
- Total places: 357 (after filtering)
- Small: ~180 places (50%)
- Medium: ~160 places (45%)
- Large: ~15 places (4%)

**Examples:**
- **Large (>200 sq km)**: Plymouth (464 sq km), Dartmouth (336 sq km), Barnstable (247 sq km), Middleborough, Freetown
- **Medium (75-200 sq km)**: Worcester, Springfield, Cambridge, Lowell, Brockton, New Bedford, Fall River
- **Small (<75 sq km)**: Boston (125 sq km), Somerville (15 sq km), Chelsea (9 sq km), most MA towns

## Why Area-Based Classification?

### Advantages

1. **Objective**: Based on measurable geographic data
2. **Consistent**: Same methodology applies across all states
3. **Meaningful**: Area correlates with urban complexity and importance
4. **Visual**: Larger places are more visually prominent on maps

### Alternative Approaches Considered

1. **Population-based**: Would require additional data; population not always available in geometry files
2. **Administrative type**: Doesn't distinguish between large and small cities
3. **Fixed thresholds**: Wouldn't account for state-to-state variation in place sizes

## Use Cases

### Large Places Layer
- **Purpose**: View major metropolitan areas
- **Use when**: Analyzing regional markets, identifying major urban centers
- **Example**: "Show me all major cities in Texas"

### Medium Places Layer
- **Purpose**: View mid-size cities and towns
- **Use when**: Analyzing suburban areas, secondary markets
- **Example**: "Show me cities that are significant but not major metros"

### Small Places Layer
- **Purpose**: View small towns and enclaves
- **Use when**: Detailed neighborhood analysis, identifying small municipalities within larger metros
- **Example**: "Show me Highland Park separately from Dallas"

## Special Cases

### Filtered Out
- **"County subdivisions not defined"**: Placeholder entries removed from all layers
- **Invalid geometries**: Places with calculation errors default to "small" category

### Enclaves
Small places completely surrounded by larger places (e.g., Highland Park within Dallas) are correctly identified as separate entities in the Small Places layer.

### Multi-polygon Places
Places with discontinuous boundaries (islands, separated sections) have their total combined area calculated.

## Technical Implementation

### Code Location
- **Configuration**: `states-config.js` - Contains state-specific thresholds
- **Calculation**: `app.js` - `calculatePolygonArea()` function
- **Categorization**: `app.js` - `loadData()` function

### Adding New States

When adding a new state:

1. Add the state configuration to `states-config.js`
2. No threshold configuration needed - universal thresholds apply automatically
3. Run `analyze_place_sizes.py` to see the distribution (optional, for validation)
4. Verify that "Large Places" contains only major cities that need subdivision

**No per-state threshold configuration required** - the universal thresholds (75 sq km and 200 sq km) apply to all states.

## Validation

To verify the classification is working correctly:

1. Open browser console
2. Load a state
3. Check console output: "✓ Loaded places: X large, Y medium, Z small"
4. Toggle each layer and verify:
   - Large places show major cities
   - Medium places show mid-size cities
   - Small places show small towns
5. Click on places to verify size categorization in popup

## Future Enhancements

Potential improvements to the classification system:

1. **Population weighting**: Combine area with population data for more nuanced classification
2. **Urban/Rural distinction**: Separate incorporated cities from CDPs
3. **Metro area grouping**: Identify places within the same metropolitan statistical area
4. **Dynamic thresholds**: Allow users to adjust thresholds via UI
5. **Named categories**: Use terms like "Major City", "Town", "Village" instead of Large/Medium/Small

## References

- Census TIGER/Line Shapefiles: https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html
- Place definitions: https://www.census.gov/programs-surveys/geography/about/glossary.html#par_textimage_13
- Shoelace formula: https://en.wikipedia.org/wiki/Shoelace_formula

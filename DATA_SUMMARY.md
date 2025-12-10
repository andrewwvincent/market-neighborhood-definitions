# Census Data Summary

## Geographic Hierarchy

### Statistical Hierarchy (Nested)
```
State
  └─ County (5 digits: STATE + COUNTY)
      └─ Tract (11 digits: STATE + COUNTY + TRACT)
          └─ Block Group (12 digits: STATE + COUNTY + TRACT + BG)
              └─ Block (15 digits: STATE + COUNTY + TRACT + BLOCK)
```

### Political/Administrative Hierarchy (Separate)
```
State
  └─ Place (7 digits: STATE + PLACE)
      - Cities, towns, CDPs
      - Can cross county boundaries
      - Do NOT align with block groups
```

**Important:** Block groups do NOT roll up to places. They are separate hierarchies. However, you can spatially intersect them to assign block groups to places.

## Massachusetts Data

### Block Groups
- **Count**: 5,109
- **File**: `data/ma_blockgroups.geojson` (7.56 MB)
- **FIPS**: 25

### Counties
- **Count**: 14
- **File**: `data/ma_counties.geojson` (0.15 MB)
- **Method**: Dissolved from block groups
- **Counties**: Barnstable, Berkshire, Bristol, Dukes, Essex, Franklin, Hampden, Hampshire, Middlesex, Nantucket, Norfolk, Plymouth, Suffolk, Worcester

### Places (Cities/Towns)
- **Count**: 357
- **File**: `data/ma_places.geojson` (7.65 MB)
- **Source**: Census TIGER/Line 2023
- **Examples**: Boston, Cambridge, Worcester, Springfield, Fall River

### Neighborhoods
- **Count**: 172
- **File**: `data/ma_neighborhoods.geojson` (0.59 MB)
- **Method**: Grid-based clustering (~30 block groups each)
- **Distribution**: 
  - Middlesex: 34 neighborhoods
  - Worcester: 22 neighborhoods
  - Essex: 20 neighborhoods
  - Suffolk: 19 neighborhoods
  - (and 10 more counties)

## Texas Data

### Block Groups
- **Count**: 18,876
- **File**: `data/tx_blockgroups.geojson` (87.98 MB)
- **FIPS**: 48

### Counties
- **Count**: 254
- **File**: `data/tx_counties.geojson` (1.74 MB)
- **Method**: Dissolved from block groups
- **Top Counties by Block Groups**:
  1. Harris County (48201): 2,830 block groups - Houston area
  2. Dallas County (48113): 1,570 block groups
  3. Tarrant County (48439): 1,246 block groups - Fort Worth area
  4. Bexar County (48029): 1,139 block groups - San Antonio area
  5. Travis County (48453): 766 block groups - Austin area

### Places (Cities/Towns)
- **Count**: 1,863
- **File**: `data/tx_places.geojson` (24.41 MB)
- **Source**: Census TIGER/Line 2023
- **Examples**: Houston, Dallas, San Antonio, Austin, Fort Worth, El Paso

### Neighborhoods
- **Status**: Not yet created
- **To create**: Run clustering script for Texas

## Data Sizes Comparison

| Layer | Massachusetts | Texas |
|-------|--------------|-------|
| Block Groups | 5,109 (7.56 MB) | 18,876 (87.98 MB) |
| Counties | 14 (0.15 MB) | 254 (1.74 MB) |
| Places | 357 (7.65 MB) | 1,863 (24.41 MB) |
| Neighborhoods | 172 (0.59 MB) | TBD |

## Scripts

### Data Extraction
- `extract_ma_data.py` - Extract MA block groups and counties
- `extract_tx_data.py` - Extract TX block groups and counties
- `download_ma_places.py` - Download MA places from Census API
- `download_tx_places_alt.py` - Download TX places from Census FTP

### Processing
- `create_proper_counties.py` - Dissolve block groups into county polygons
- `create_neighborhoods.py` - Cluster block groups into neighborhoods
- `add_county_names.py` - Add proper county names

## Next Steps

1. **Create TX Neighborhoods**: Run clustering for Texas
2. **State Selector**: Add UI to switch between MA and TX
3. **Spatial Assignment**: Assign block groups to places using spatial intersection
4. **Markets**: Define market areas (metro regions)
5. **Assignment Interface**: Build UI for manual assignment/editing

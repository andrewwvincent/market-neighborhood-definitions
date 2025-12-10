# Adding New States

This guide explains how to add support for additional states to the map application.

## Current States
- ✅ Massachusetts (MA)
- ✅ Texas (TX)

## Infrastructure

The application uses a centralized configuration system that makes adding new states straightforward:

### Files
1. **`states-config.js`** - State configuration (center, zoom, file paths, counts)
2. **`app.js`** - Main application (automatically uses config)
3. **`index.html`** - UI with state selector dropdown

## Steps to Add a New State

### 1. Extract State Data

Create a script similar to `extract_tx_data.py`:

```python
# Example: extract_ca_data.py for California
TX_FIPS = '06'  # California FIPS code

# Extract block groups and create counties
# See extract_tx_data.py for full template
```

Run the extraction:
```bash
python extract_ca_data.py
```

This creates:
- `data/ca_blockgroups.geojson`
- `data/ca_counties.geojson`

### 2. Download Places

Create a script similar to `download_tx_places_alt.py`:

```python
# Example: download_ca_places.py
url = "https://www2.census.gov/geo/tiger/TIGER2023/PLACE/tl_2023_06_place.zip"
# See download_tx_places_alt.py for full template
```

Run the download:
```bash
python download_ca_places.py
```

This creates:
- `data/ca_places.geojson`

### 3. (Optional) Create Neighborhoods

Run the clustering script:
```bash
python create_neighborhoods.py --state CA
```

This creates:
- `data/ca_neighborhoods.geojson`

### 4. Add to Configuration

Edit `states-config.js` and add the new state:

```javascript
const STATES_CONFIG = {
    MA: { ... },
    TX: { ... },
    CA: {
        name: 'California',
        fips: '06',
        center: [36.7783, -119.4179],  // Geographic center
        zoom: 6,
        files: {
            blockGroups: 'data/ca_blockgroups.geojson',
            counties: 'data/ca_counties.geojson',
            places: 'data/ca_places.geojson',
            neighborhoods: 'data/ca_neighborhoods.geojson'  // or null if not created
        },
        counts: {
            blockGroups: 23000,  // Approximate
            counties: 58,
            places: 1500,  // Approximate
            neighborhoods: 0
        }
    }
};
```

### 5. Add to Dropdown

Edit `index.html` and add an option to the state selector:

```html
<select id="state-selector" onchange="changeState(this.value)">
    <option value="MA">Massachusetts</option>
    <option value="TX">Texas</option>
    <option value="CA">California</option>
</select>
```

### 6. Test

1. Refresh the browser
2. Select the new state from the dropdown
3. Verify all layers load correctly

## State FIPS Codes

Common state FIPS codes for reference:

| State | FIPS | State | FIPS |
|-------|------|-------|------|
| Alabama | 01 | Montana | 30 |
| Alaska | 02 | Nebraska | 31 |
| Arizona | 04 | Nevada | 32 |
| Arkansas | 05 | New Hampshire | 33 |
| California | 06 | New Jersey | 34 |
| Colorado | 08 | New Mexico | 35 |
| Connecticut | 09 | New York | 36 |
| Delaware | 10 | North Carolina | 37 |
| Florida | 12 | North Dakota | 38 |
| Georgia | 13 | Ohio | 39 |
| Hawaii | 15 | Oklahoma | 40 |
| Idaho | 16 | Oregon | 41 |
| Illinois | 17 | Pennsylvania | 42 |
| Indiana | 18 | Rhode Island | 44 |
| Iowa | 19 | South Carolina | 45 |
| Kansas | 20 | South Dakota | 46 |
| Kentucky | 21 | Tennessee | 47 |
| Louisiana | 22 | Texas | 48 |
| Maine | 23 | Utah | 49 |
| Maryland | 24 | Vermont | 50 |
| Massachusetts | 25 | Virginia | 51 |
| Michigan | 26 | Washington | 53 |
| Minnesota | 27 | West Virginia | 54 |
| Mississippi | 28 | Wisconsin | 55 |
| Missouri | 29 | Wyoming | 56 |

## Automation Script (Future)

To add all 50 states, create a batch script:

```python
# add_all_states.py
STATES = {
    'AL': '01', 'AK': '02', 'AZ': '04', ...
}

for state_code, fips in STATES.items():
    extract_state_data(state_code, fips)
    download_places(state_code, fips)
    create_neighborhoods(state_code)
    update_config(state_code)
```

## File Size Considerations

Large states (TX, CA, FL, NY) have large data files:
- **Texas**: 88 MB block groups, 24 MB places
- **California**: ~100 MB block groups, ~30 MB places

For production:
1. Use vector tiles instead of GeoJSON
2. Implement lazy loading (only load visible areas)
3. Simplify geometries for web display
4. Use a backend API to serve filtered data

## Testing Checklist

When adding a new state:
- [ ] Block groups load and display
- [ ] Counties load and display with proper boundaries
- [ ] Places load and display
- [ ] Neighborhoods load (if created)
- [ ] Map centers correctly on the state
- [ ] Zoom level is appropriate
- [ ] Info box shows correct counts
- [ ] State info updates correctly
- [ ] Switching between states works smoothly

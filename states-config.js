// State configuration for multi-state support
const STATES_CONFIG = {
    MA: {
        name: 'Massachusetts',
        fips: '25',
        center: [42.4072, -71.3824],
        zoom: 8,
        files: {
            blockGroups: 'data/ma_blockgroups.geojson',
            counties: 'data/ma_counties.geojson',
            places: 'data/ma_places.geojson',
            neighborhoods: 'data/ma_neighborhoods.geojson'
        },
        counts: {
            blockGroups: 5109,
            counties: 14,
            places: 357,
            neighborhoods: 172
        }
    },
    TX: {
        name: 'Texas',
        fips: '48',
        center: [31.9686, -99.9018],
        zoom: 6,
        files: {
            blockGroups: 'data/tx_blockgroups.geojson',
            counties: 'data/tx_counties.geojson',
            places: 'data/tx_places.geojson',
            neighborhoods: null  // Not yet created
        },
        counts: {
            blockGroups: 18876,
            counties: 254,
            places: 1863,
            neighborhoods: 0
        }
    }
};

// Universal place size thresholds (in sq km)
// Based on MA analysis which had reasonable categories
// Large places are those that truly need neighborhood subdivision
const PLACE_THRESHOLDS = {
    medium: 75,    // ~75 sq km - roughly 8.5km x 8.5km
    large: 200     // ~200 sq km - roughly 14km x 14km, major cities only
};

// Default state
const DEFAULT_STATE = 'MA';

// Export for use in app.js
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { STATES_CONFIG, DEFAULT_STATE, PLACE_THRESHOLDS };
}

// Current state
let currentState = DEFAULT_STATE;

// Helper: Calculate polygon area (rough approximation in sq km)
function calculatePolygonArea(coordinates) {
    if (!coordinates || coordinates.length < 3) return 0;
    
    let area = 0;
    for (let i = 0; i < coordinates.length - 1; i++) {
        const [x1, y1] = coordinates[i];
        const [x2, y2] = coordinates[i + 1];
        area += (x1 * y2) - (x2 * y1);
    }
    area = Math.abs(area / 2);
    
    // Convert from square degrees to square km (rough approximation)
    // At mid-latitudes, 1 degree ≈ 111 km
    return area * 111 * 111;
}

// Map state
let map;
let layers = {
    blockGroups: {
        visible: true,
        opacity: 0.6,
        color: '#3b82f6',
        layer: null,
        data: null
    },
    largePlaces: {
        visible: false,
        opacity: 0.35,
        color: '#dc2626',
        layer: null,
        data: null
    },
    mediumPlaces: {
        visible: false,
        opacity: 0.3,
        color: '#ec4899',
        layer: null,
        data: null
    },
    smallPlaces: {
        visible: false,
        opacity: 0.25,
        color: '#a855f7',
        layer: null,
        data: null
    },
    counties: {
        visible: false,
        opacity: 0.3,
        color: '#f59e0b',
        layer: null,
        data: null
    }
};

// Initialize map
function initMap() {
    const config = STATES_CONFIG[currentState];
    
    // Create map centered on current state
    map = L.map('map').setView(config.center, config.zoom);

    // Add base tile layer (OpenStreetMap - free, no API key needed)
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19
    }).addTo(map);

    // Load data for current state
    loadData();
}

// Load GeoJSON data for current state
async function loadData() {
    const loading = document.getElementById('loading');
    loading.classList.add('active');
    
    const config = STATES_CONFIG[currentState];
    console.log(`Loading data for ${config.name}...`);

    try {
        // Load block groups
        console.log('Loading block groups...');
        const bgResponse = await fetch(config.files.blockGroups);
        
        if (bgResponse.ok) {
            layers.blockGroups.data = await bgResponse.json();
            console.log(`✓ Loaded ${layers.blockGroups.data.features.length} block groups`);
        } else {
            console.warn('Could not load block groups data.');
            layers.blockGroups.data = { type: 'FeatureCollection', features: [] };
        }
        
        // Load counties
        console.log('Loading counties...');
        const countyResponse = await fetch(config.files.counties);
        
        if (countyResponse.ok) {
            layers.counties.data = await countyResponse.json();
            console.log(`✓ Loaded ${layers.counties.data.features.length} counties`);
        } else {
            console.warn('Could not load counties data.');
            layers.counties.data = { type: 'FeatureCollection', features: [] };
        }
        
        // Load places and split by size
        console.log('Loading places and categorizing by size...');
        const placesResponse = await fetch(config.files.places);
        
        if (placesResponse.ok) {
            const placesData = await placesResponse.json();
            
            // Calculate areas and categorize
            const largePlaces = [];
            const mediumPlaces = [];
            const smallPlaces = [];
            
            // Universal thresholds (in sq km)
            // Large places (>200 sq km) are major cities that need neighborhood subdivision
            const thresholds = PLACE_THRESHOLDS;
            
            placesData.features.forEach(feature => {
                // Skip "County subdivisions not defined" entries
                const name = feature.properties?.NAME || '';
                if (name.toLowerCase().includes('county subdivisions not defined')) {
                    return; // Skip this feature
                }
                
                try {
                    // Calculate area from geometry
                    const geom = feature.geometry;
                    let area = 0;
                    
                    if (geom.type === 'Polygon') {
                        area = calculatePolygonArea(geom.coordinates[0]);
                    } else if (geom.type === 'MultiPolygon') {
                        geom.coordinates.forEach(poly => {
                            area += calculatePolygonArea(poly[0]);
                        });
                    }
                    
                    // Categorize by size
                    if (area > thresholds.large) {
                        largePlaces.push(feature);
                    } else if (area > thresholds.medium) {
                        mediumPlaces.push(feature);
                    } else {
                        smallPlaces.push(feature);
                    }
                } catch (e) {
                    // Default to small if calculation fails
                    smallPlaces.push(feature);
                }
            });
            
            layers.largePlaces.data = { type: 'FeatureCollection', features: largePlaces };
            layers.mediumPlaces.data = { type: 'FeatureCollection', features: mediumPlaces };
            layers.smallPlaces.data = { type: 'FeatureCollection', features: smallPlaces };
            
            console.log(`✓ Loaded places: ${largePlaces.length} large, ${mediumPlaces.length} medium, ${smallPlaces.length} small`);
        } else {
            console.warn('Could not load places data.');
            layers.largePlaces.data = { type: 'FeatureCollection', features: [] };
            layers.mediumPlaces.data = { type: 'FeatureCollection', features: [] };
            layers.smallPlaces.data = { type: 'FeatureCollection', features: [] };
        }
        
        // Load block group to place assignments
        console.log('Loading block group assignments...');
        const assignmentFile = `data/${currentState.toLowerCase()}_bg_place_assignments.json`;
        try {
            const assignmentResponse = await fetch(assignmentFile);
            if (assignmentResponse.ok) {
                window.bgPlaceAssignments = await assignmentResponse.json();
                console.log(`✓ Loaded assignments: ${window.bgPlaceAssignments.assigned} block groups assigned`);
            } else {
                console.warn('No assignment data available');
                window.bgPlaceAssignments = null;
            }
        } catch (e) {
            console.warn('Could not load assignment data');
            window.bgPlaceAssignments = null;
        }
        
        
        console.log(`✓ All data loaded for ${config.name}`);
        
        // Update info box
        updateInfoBox();
        
        // Initialize layers
        updateLayers();
        
    } catch (error) {
        console.error('Error loading data:', error);
        alert('Error loading map data. See console for details.');
    } finally {
        loading.classList.remove('active');
    }
}

// Update map layers
function updateLayers() {
    // Update each layer
    Object.keys(layers).forEach(layerName => {
        const layerConfig = layers[layerName];
        
        // Remove existing layer if it exists
        if (layerConfig.layer) {
            map.removeLayer(layerConfig.layer);
            layerConfig.layer = null;
        }
        
        // Add layer if visible and has data
        if (layerConfig.visible && layerConfig.data && layerConfig.data.features.length > 0) {
            // Special handling for counties (GeometryCollection)
            if (layerName === 'counties') {
                layerConfig.layer = L.geoJSON(layerConfig.data, {
                    style: {
                        fillColor: layerConfig.color,
                        fillOpacity: layerConfig.opacity,
                        color: getDarkerColor(layerConfig.color),
                        weight: 3,
                        opacity: 1
                    },
                    onEachFeature: (feature, layer) => {
                        if (feature.properties) {
                            const props = feature.properties;
                            let popupContent = `<div style="font-family: sans-serif; min-width: 200px;">`;
                            popupContent += `<strong style="font-size: 14px;">${props.NAME || 'County'}</strong><br>`;
                            popupContent += `<hr style="margin: 8px 0;">`;
                            popupContent += `GEOID: ${props.GEOID}<br>`;
                            popupContent += `Block Groups: ${props.BlockGroupCount || 0}<br>`;
                            if (props.TotalPopulation) {
                                popupContent += `Population: ${props.TotalPopulation.toLocaleString()}<br>`;
                            }
                            popupContent += `</div>`;
                            layer.bindPopup(popupContent);
                        }
                    }
                }).addTo(map);
            } else if (layerName === 'largePlaces' || layerName === 'mediumPlaces' || layerName === 'smallPlaces') {
                // Places categorized by size
                const sizeLabel = layerName === 'largePlaces' ? 'Large' : layerName === 'mediumPlaces' ? 'Medium' : 'Small';
                const weight = layerName === 'largePlaces' ? 3 : layerName === 'mediumPlaces' ? 2 : 1.5;
                
                layerConfig.layer = L.geoJSON(layerConfig.data, {
                    style: {
                        fillColor: layerConfig.color,
                        fillOpacity: layerConfig.opacity,
                        color: getDarkerColor(layerConfig.color),
                        weight: weight,
                        opacity: 0.9
                    },
                    onEachFeature: (feature, layer) => {
                        if (feature.properties) {
                            const props = feature.properties;
                            let popupContent = `<div style="font-family: sans-serif; min-width: 200px;">`;
                            popupContent += `<strong style="font-size: 14px; color: ${layerConfig.color};">${props.NAME || 'Place'}</strong><br>`;
                            popupContent += `<hr style="margin: 8px 0;">`;
                            popupContent += `Size: ${sizeLabel} Place<br>`;
                            if (props.GEOID) popupContent += `GEOID: ${props.GEOID}<br>`;
                            popupContent += `</div>`;
                            layer.bindPopup(popupContent);
                        }
                    }
                }).addTo(map);
            } else if (layerName === 'neighborhoods') {
                // Neighborhoods with dissolved boundaries
                layerConfig.layer = L.geoJSON(layerConfig.data, {
                    style: {
                        fillColor: layerConfig.color,
                        fillOpacity: layerConfig.opacity,
                        color: getDarkerColor(layerConfig.color),
                        weight: 2.5,
                        opacity: 1
                    },
                    onEachFeature: (feature, layer) => {
                        if (feature.properties) {
                            const props = feature.properties;
                            let popupContent = `<div style="font-family: sans-serif; min-width: 220px;">`;
                            popupContent += `<strong style="font-size: 15px; color: #10b981;">${props.name || 'Neighborhood'}</strong><br>`;
                            popupContent += `<hr style="margin: 8px 0; border-color: #d1d5db;">`;
                            popupContent += `<div style="font-size: 13px;">`;
                            popupContent += `<strong>ID:</strong> ${props.neighborhood_id}<br>`;
                            popupContent += `<strong>County:</strong> ${props.county_name}<br>`;
                            popupContent += `<strong>Block Groups:</strong> ${props.block_group_count || 0}<br>`;
                            popupContent += `</div>`;
                            popupContent += `</div>`;
                            layer.bindPopup(popupContent);
                        }
                    }
                }).addTo(map);
            } else {
                // Standard handling for other layers
                layerConfig.layer = L.geoJSON(layerConfig.data, {
                    style: {
                        fillColor: layerConfig.color,
                        fillOpacity: layerConfig.opacity,
                        color: getDarkerColor(layerConfig.color),
                        weight: layerName === 'markets' ? 3 : 1,
                        opacity: 0.8
                    },
                    onEachFeature: (feature, layer) => {
                        // Add popup with feature info
                        if (feature.properties) {
                            let popupContent = `<div style="font-family: sans-serif;">`;
                            popupContent += `<strong>${getLayerDisplayName(layerName)}</strong><br>`;
                            
                            // Add relevant properties
                            Object.keys(feature.properties).slice(0, 5).forEach(key => {
                                popupContent += `${key}: ${feature.properties[key]}<br>`;
                            });
                            
                            popupContent += `</div>`;
                            layer.bindPopup(popupContent);
                        }
                    }
                }).addTo(map);
            }
        }
    });
}

// Toggle layer visibility
function toggleLayer(layerName) {
    const layer = layers[layerName];
    layer.visible = !layer.visible;
    
    // Update UI
    const btn = document.getElementById(`toggle-${layerName.toLowerCase()}`);
    const controls = document.getElementById(`controls-${layerName.toLowerCase()}`);
    
    if (layer.visible) {
        btn.classList.add('active');
        btn.innerHTML = '👁️ Visible';
        controls.style.display = 'block';
    } else {
        btn.classList.remove('active');
        btn.innerHTML = '👁️‍🗨️ Hidden';
        controls.style.display = 'none';
    }
    
    // Update map
    updateLayers();
}

// Update layer opacity
function updateOpacity(layerName, value) {
    const opacity = value / 100;
    layers[layerName].opacity = opacity;
    
    // Update UI
    document.getElementById(`opacity-${layerName.toLowerCase()}-value`).textContent = `${value}%`;
    
    // Update map
    updateLayers();
}

// Update layer color
function updateColor(layerName, color) {
    layers[layerName].color = color;
    
    // Update map
    updateLayers();
}

// Helper: Get darker version of color for borders
function getDarkerColor(hex) {
    // Convert hex to RGB
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    
    // Darken by 30%
    const darken = (val) => Math.floor(val * 0.7);
    
    // Convert back to hex
    const toHex = (val) => val.toString(16).padStart(2, '0');
    
    return `#${toHex(darken(r))}${toHex(darken(g))}${toHex(darken(b))}`;
}

// Helper: Get display name for layer
function getLayerDisplayName(layerName) {
    const names = {
        blockGroups: 'Block Group',
        largePlaces: 'Large Place',
        mediumPlaces: 'Medium Place',
        smallPlaces: 'Small Place',
        counties: 'County (Market)'
    };
    return names[layerName] || layerName;
}

// Change state
async function changeState(stateCode) {
    if (stateCode === currentState) return;
    
    console.log(`Changing state from ${currentState} to ${stateCode}`);
    currentState = stateCode;
    
    const config = STATES_CONFIG[currentState];
    
    // Clear existing layers
    Object.keys(layers).forEach(layerName => {
        if (layers[layerName].layer) {
            map.removeLayer(layers[layerName].layer);
            layers[layerName].layer = null;
        }
        layers[layerName].data = null;
    });
    
    // Recenter map
    map.setView(config.center, config.zoom);
    
    // Reload data
    await loadData();
}

// Update info box with current state info
function updateInfoBox() {
    const config = STATES_CONFIG[currentState];
    const infoBox = document.getElementById('info-box');
    const stateInfo = document.getElementById('state-info');
    
    const bgCount = layers.blockGroups.data?.features.length || 0;
    const countyCount = layers.counties.data?.features.length || 0;
    const largeCount = layers.largePlaces.data?.features.length || 0;
    const mediumCount = layers.mediumPlaces.data?.features.length || 0;
    const smallCount = layers.smallPlaces.data?.features.length || 0;
    
    // Update info box
    infoBox.innerHTML = `
        <h3>💡 ${config.name}</h3>
        <p>Viewing ${bgCount.toLocaleString()} block groups across ${countyCount} counties (markets). 
        Toggle layers to explore different geographic boundaries.</p>
    `;
    
    // Update state info in dropdown area
    const assignedCount = window.bgPlaceAssignments?.assigned || 0;
    const assignmentPct = bgCount > 0 ? Math.round((assignedCount / bgCount) * 100) : 0;
    
    stateInfo.innerHTML = `
        ${bgCount.toLocaleString()} block groups • ${countyCount} counties<br>
        ${largeCount} large • ${mediumCount} medium • ${smallCount} small places<br>
        ${assignedCount.toLocaleString()} BGs assigned (${assignmentPct}%)
    `;
}

// Toggle block group visualization for a place category
function togglePlaceBlockGroups(placeCategory, show) {
    if (!window.bgPlaceAssignments) {
        console.warn('No assignment data loaded');
        return;
    }
    
    // Remove existing layers if any
    const perimeterLayerName = `bg_perimeter_${placeCategory}`;
    const interiorLayerName = `bg_interior_${placeCategory}`;
    
    if (window[perimeterLayerName]) {
        map.removeLayer(window[perimeterLayerName]);
        delete window[perimeterLayerName];
    }
    if (window[interiorLayerName]) {
        map.removeLayer(window[interiorLayerName]);
        delete window[interiorLayerName];
    }
    
    if (!show) return;
    
    // Get the color for this place category
    const categoryColors = {
        'large': '#dc2626',
        'medium': '#ec4899',
        'small': '#a855f7'
    };
    
    const highlightColor = categoryColors[placeCategory];
    
    // 1. Create interior block group borders (thin)
    const assignedBGIds = new Set();
    
    for (const [placeId, placeInfo] of Object.entries(window.bgPlaceAssignments.place_summary)) {
        if (placeInfo.category === placeCategory) {
            placeInfo.blockgroups.forEach(bgId => assignedBGIds.add(bgId));
        }
    }
    
    const interiorFeatures = layers.blockGroups.data.features.filter(feature => {
        return assignedBGIds.has(feature.properties.GEOID);
    });
    
    console.log(`Showing ${interiorFeatures.length} block groups for ${placeCategory} places`);
    
    // Add interior borders (thin, dark for visibility)
    window[interiorLayerName] = L.geoJSON({
        type: 'FeatureCollection',
        features: interiorFeatures
    }, {
        style: {
            fillColor: 'transparent',
            fillOpacity: 0,
            color: '#1f2937',  // Dark gray/blue for clear visibility
            weight: 1,  // Thin for interior
            opacity: 0.6
        },
        onEachFeature: (feature, layer) => {
            if (feature.properties) {
                const props = feature.properties;
                const assignment = window.bgPlaceAssignments.assignments[props.GEOID];
                const placeInfo = window.bgPlaceAssignments.place_summary[assignment];
                
                let popupContent = `<div style="font-family: sans-serif; min-width: 200px;">`;
                popupContent += `<strong style="font-size: 14px; color: ${highlightColor};">Block Group</strong><br>`;
                popupContent += `<hr style="margin: 8px 0;">`;
                popupContent += `GEOID: ${props.GEOID}<br>`;
                if (placeInfo) {
                    popupContent += `<strong>Assigned to:</strong> ${placeInfo.name}<br>`;
                    popupContent += `Category: ${placeInfo.category}<br>`;
                }
                popupContent += `</div>`;
                layer.bindPopup(popupContent);
            }
        }
    }).addTo(map);
    
    // 2. Create dissolved perimeter borders (thick) - add on top
    const dissolvedFeatures = [];
    
    for (const [placeId, boundary] of Object.entries(window.bgPlaceAssignments.dissolved_boundaries)) {
        if (boundary.properties.category === placeCategory) {
            dissolvedFeatures.push(boundary);
        }
    }
    
    console.log(`Showing ${dissolvedFeatures.length} ${placeCategory} places with thick perimeter borders`);
    
    // Add perimeter borders (thick, bold)
    window[perimeterLayerName] = L.geoJSON({
        type: 'FeatureCollection',
        features: dissolvedFeatures
    }, {
        style: {
            fillColor: 'transparent',
            fillOpacity: 0,
            color: highlightColor,
            weight: 4,  // Thick for perimeter
            opacity: 1.0
        },
        onEachFeature: (feature, layer) => {
            if (feature.properties) {
                const props = feature.properties;
                
                let popupContent = `<div style="font-family: sans-serif; min-width: 200px;">`;
                popupContent += `<strong style="font-size: 14px; color: ${highlightColor};">${props.place_name}</strong><br>`;
                popupContent += `<hr style="margin: 8px 0;">`;
                popupContent += `Category: ${props.category} place<br>`;
                popupContent += `Block Groups: ${props.blockgroup_count}<br>`;
                popupContent += `</div>`;
                layer.bindPopup(popupContent);
            }
        }
    }).addTo(map);
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', initMap);

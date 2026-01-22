let map;
let marker;
let circle;
let currentLat = 51.5;
let currentLon = -0.01;
let currentRadius = 5000;

// Initialize the map
function initMap() {
    // Create map centered on UK
    map = L.map('map').setView([currentLat, currentLon], 6);

    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 18
    }).addTo(map);

    // Add click handler to map
    map.on('click', function(e) {
        setLocation(e.latlng.lat, e.latlng.lng);
    });
}

// Set location and update UI
function setLocation(lat, lon) {
    currentLat = lat;
    currentLon = lon;

    // Update input fields
    document.getElementById('latitude').value = lat.toFixed(4);
    document.getElementById('longitude').value = lon.toFixed(4);

    // Update map marker and circle
    updateMapVisuals();
}

// Update map marker and circle
function updateMapVisuals(autoFitToCircle = true) {
    // Remove existing marker and circle
    if (marker) {
        map.removeLayer(marker);
    }
    if (circle) {
        map.removeLayer(circle);
    }

    // Add new marker
    marker = L.marker([currentLat, currentLon]).addTo(map);

    // Add new circle
    circle = L.circle([currentLat, currentLon], {
        radius: currentRadius,
        color: '#3498db',
        fillColor: '#3498db',
        fillOpacity: 0.2,
        weight: 2
    }).addTo(map);

    // // Fit map to circle bounds
    // if (autoFitToCircle) {
    //     map.fitBounds(circle.getBounds(), { padding: [50, 50] });
    // }
}

// Update radius display
function updateRadiusDisplay() {
    const radiusKm = (currentRadius / 1000).toFixed(1);
    document.getElementById('radius-display').textContent = `${currentRadius}m (${radiusKm}km)`;
}

// Perform population analysis
async function analyzePopulation() {
    const resultsDiv = document.getElementById('results');
    const errorDiv = document.getElementById('error');
    const loadingDiv = document.getElementById('loading');
    const analyzeBtn = document.getElementById('analyze-btn');

    // Hide previous results/errors
    resultsDiv.style.display = 'none';
    errorDiv.style.display = 'none';
    loadingDiv.style.display = 'block';
    analyzeBtn.disabled = true;

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                lat: currentLat,
                lon: currentLon,
                radius: currentRadius
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Analysis failed');
        }

        // Display results
        document.getElementById('result-population').textContent =
            data.population.toLocaleString();
        document.getElementById('result-area').textContent =
            `${data.area_km2.toLocaleString()} km²`;

        const density = (data.population / data.area_km2).toFixed(0);
        document.getElementById('result-density').textContent =
            `${parseFloat(density).toLocaleString()} people/km²`;

        resultsDiv.style.display = 'block';

        if (data.error) {
            errorDiv.textContent = data.error;
            errorDiv.style.display = 'block';
        }

    } catch (error) {
        errorDiv.textContent = `Error: ${error.message}`;
        errorDiv.style.display = 'block';
    } finally {
        loadingDiv.style.display = 'none';
        analyzeBtn.disabled = false;
    }
}

// Event listeners
document.addEventListener('DOMContentLoaded', function() {
    // Initialize map
    initMap();
    updateMapVisuals(false);
    updateRadiusDisplay();

    // Latitude input
    document.getElementById('latitude').addEventListener('change', function(e) {
        const lat = parseFloat(e.target.value);
        if (!isNaN(lat) && lat >= -90 && lat <= 90) {
            currentLat = lat;
            updateMapVisuals();
        }
    });

    // Longitude input
    document.getElementById('longitude').addEventListener('change', function(e) {
        const lon = parseFloat(e.target.value);
        if (!isNaN(lon) && lon >= -180 && lon <= 180) {
            currentLon = lon;
            updateMapVisuals();
        }
    });

    // Radius input (text)
    document.getElementById('radius').addEventListener('change', function(e) {
        const radius = parseFloat(e.target.value);
        if (!isNaN(radius) && radius > 0) {
            currentRadius = radius;
            document.getElementById('radius-slider').value = radius;
            updateRadiusDisplay();
            updateMapVisuals();
        }
    });

    // Radius slider
    document.getElementById('radius-slider').addEventListener('input', function(e) {
        currentRadius = parseFloat(e.target.value);
        document.getElementById('radius').value = currentRadius;
        updateRadiusDisplay();
        updateMapVisuals();
    });

    // Analyze button
    document.getElementById('analyze-btn').addEventListener('click', function() {
        analyzePopulation();
    });

    // Allow Enter key to trigger analysis
    document.getElementById('latitude').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') analyzePopulation();
    });
    document.getElementById('longitude').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') analyzePopulation();
    });
    document.getElementById('radius').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') analyzePopulation();
    });
});

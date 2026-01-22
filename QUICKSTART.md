# Quick Start Guide

## What This Application Does

This application solves a **vector-raster geospatial problem**:

- **Input (Vector)**: A circular area defined by:
  - Center point (latitude, longitude)
  - Radius (in meters)

- **Data (Raster)**: UK population grid at 100m resolution

- **Output**: Total population within the circular area

## Why Coordinate Transformation is Needed

The application transforms coordinates from WGS84 (lat/lon) to British National Grid (EPSG:27700) for accurate buffering:

1. **Problem with lat/lon**: Degrees don't represent equal distances
   - 1° latitude ≈ 111 km everywhere
   - 1° longitude varies (at London: 1° ≈ 70 km)
   - Buffering in degrees creates ellipses, not circles

2. **Solution with BNG**: Meters are uniform
   - 1 meter = 1 meter in all directions
   - Creates true circles
   - Accurate area calculations

## Running the Application

### Quick Start

```bash
./run.sh
```

Then open: http://localhost:5000

### Manual Start

```bash
source venv/bin/activate
python app.py
```

### Run Tests

```bash
source venv/bin/activate
python test_analysis.py
```

## Using the Web Interface

1. **Select a location**:
   - Click on the map, OR
   - Enter latitude/longitude manually

2. **Adjust the radius**:
   - Use the slider for quick adjustments (500m - 50km)
   - Or enter a precise value

3. **Analyze**:
   - Click "Analyze Population"
   - Results show total population, area, and density

## Project Structure

```
geo/
├── app.py                     # Flask web server
├── geo_analysis.py            # Core geospatial logic
├── test_analysis.py           # Test script
├── run.sh                     # Startup script
├── requirements.txt           # Python dependencies
├── README.md                  # Full documentation
├── gbr_pop_2025_CN_100m_R2025A_v1.tif  # Population raster
├── static/
│   ├── map.js                # Frontend JavaScript
│   └── style.css             # Styling
└── templates/
    └── index.html            # Main page
```

## Example Results

| Location | Radius | Population | Density |
|----------|--------|------------|---------|
| London | 5 km | 906,034 | 11,536/km² |
| Manchester | 5 km | 476,943 | 6,073/km² |
| Birmingham | 5 km | 475,630 | 6,056/km² |
| Lake District | 5 km | 972 | 12/km² |

## Python API Usage

```python
from geo_analysis import PopulationAnalyzer

# Initialize
analyzer = PopulationAnalyzer('gbr_pop_2025_CN_100m_R2025A_v1.tif')

# Analyze
result = analyzer.analyze_radius(
    lat=51.5074,    # London
    lon=-0.1278,
    radius_meters=5000
)

print(f"Population: {result['population']:,}")
# Output: Population: 906,034

analyzer.close()
```

## Technical Implementation

### The Vector-Raster Analysis Process

```
User Input (lat, lon, radius)
           ↓
Transform to British National Grid (EPSG:27700)
           ↓
Create circular buffer (in meters)
           ↓
Transform circle back to WGS84
           ↓
Mask raster with circle geometry
           ↓
Extract cell values within circle
           ↓
Sum population values
           ↓
Return total population
```

### Key Libraries

- **rasterio**: Read and mask raster data
- **shapely**: Create and manipulate geometries
- **pyproj**: Transform between coordinate systems
- **numpy**: Array operations and summation
- **Flask**: Web framework
- **Leaflet.js**: Interactive maps

## REST API

### POST /api/analyze

```json
{
  "lat": 51.5074,
  "lon": -0.1278,
  "radius": 5000
}
```

Returns:
```json
{
  "population": 906034,
  "area_km2": 78.54,
  "center_lat": 51.5074,
  "center_lon": -0.1278,
  "radius_meters": 5000
}
```

### GET /api/info

Returns information about the raster dataset (CRS, bounds, resolution).

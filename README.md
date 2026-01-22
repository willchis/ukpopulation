# UK Population Radius Analysis

A web application that performs vector-raster geospatial analysis to calculate population within a specified radius around any location in the United Kingdom.

## Overview

This application solves a classic vector-raster problem:
- **Vector input**: A circular area defined by a center point (lat/lon) and radius
- **Raster data**: UK population grid (100m resolution)
- **Output**: Total population within the circular area

## Features

- Interactive web map for selecting locations
- Click on map or enter coordinates manually
- Adjustable radius (500m to 50km)
- Real-time population calculation
- Population density statistics
- Beautiful, responsive UI

## Installation

1. Create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Web Application

```bash
source venv/bin/activate
python app.py
```

Then open your browser to: http://localhost:5000

### Using the Python API

```python
from geo_analysis import PopulationAnalyzer

# Initialize analyzer with raster file
analyzer = PopulationAnalyzer('gbr_pop_2025_CN_100m_R2025A_v1.tif')

# Analyze population within 5km of London center
result = analyzer.analyze_radius(
    lat=51.5074,
    lon=-0.1278,
    radius_meters=5000
)

print(f"Population: {result['population']:,}")
print(f"Area: {result['area_km2']} km²")

# Close when done
analyzer.close()
```

## Technical Details

### Coordinate Transformation

The application handles the vector-raster problem through careful coordinate transformation:

1. Input coordinates are in WGS84 (EPSG:4326) - latitude/longitude
2. For accurate distance-based buffering, coordinates are transformed to British National Grid (EPSG:27700)
3. A circular buffer is created in meters
4. The circle is transformed back to WGS84 to match the raster CRS
5. Raster values within the circle are extracted and summed

### Why Coordinate Transformation?

Buffering in lat/lon degrees creates distorted ellipses because:
- 1° latitude ≈ 111 km everywhere
- 1° longitude varies by latitude (at London: 1° ≈ 70 km)

By transforming to British National Grid (a projected coordinate system using meters), we ensure:
- Equal distances in all directions
- Accurate circular buffers
- Correct area calculations

### Architecture

```
geo/
├── app.py                 # Flask web application
├── geo_analysis.py        # Core geospatial analysis logic
├── static/
│   ├── map.js            # Frontend map interactions
│   └── style.css         # Styling
├── templates/
│   └── index.html        # Main web page
├── requirements.txt       # Python dependencies
└── gbr_pop_2025_CN_100m_R2025A_v1.tif  # Population raster data
```

## API Endpoints

### POST /api/analyze

Analyze population within a radius.

**Request:**
```json
{
  "lat": 51.5074,
  "lon": -0.1278,
  "radius": 5000
}
```

**Response:**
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

Get information about the raster dataset.

## Example Results

| Location | Radius | Population | Density |
|----------|--------|------------|---------|
| London | 5 km | 906,034 | 11,539 people/km² |
| Manchester | 5 km | 476,943 | 6,071 people/km² |
| Birmingham | 5 km | 475,630 | 6,056 people/km² |
| Lake District | 5 km | 972 | 12 people/km² |

## Data Source

Population raster: UK Population 2025 (100m resolution)
- Format: GeoTIFF
- CRS: WGS84 (EPSG:4326)
- Resolution: ~100m cells
- Coverage: United Kingdom

## Dependencies

- Flask: Web framework
- rasterio: Raster data I/O and processing
- shapely: Geometric operations
- pyproj: Coordinate transformations
- numpy: Numerical operations
- rasterstats: Raster statistics utilities

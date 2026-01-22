from flask import Flask, render_template, request, jsonify
from geo_analysis import PopulationAnalyzer
import os

app = Flask(__name__)

# Initialize the population analyzer with the raster file
RASTER_PATH = os.path.join(os.path.dirname(__file__), 'gbr_pop_2025_CN_100m_R2025A_v1.tif')
analyzer = None


def get_analyzer():
    """Get or create the analyzer instance."""
    global analyzer
    if analyzer is None:
        analyzer = PopulationAnalyzer(RASTER_PATH)
    return analyzer


@app.route('/')
def index():
    """Serve the main application page."""
    return render_template('index.html')


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """API endpoint to analyze population within a radius.

    Expected JSON payload:
    {
        "lat": float,
        "lon": float,
        "radius": float  (in meters)
    }

    Returns:
    {
        "population": int,
        "area_km2": float,
        "center_lat": float,
        "center_lon": float,
        "radius_meters": float
    }
    """
    try:
        data = request.get_json()

        # Validate input
        if not data:
            return jsonify({"error": "No data provided"}), 400

        lat = data.get('lat')
        lon = data.get('lon')
        radius = data.get('radius')

        if lat is None or lon is None or radius is None:
            return jsonify({"error": "Missing required fields: lat, lon, radius"}), 400

        # Convert to appropriate types
        try:
            lat = float(lat)
            lon = float(lon)
            radius = float(radius)
        except (ValueError, TypeError):
            return jsonify({"error": "lat, lon, and radius must be numeric values"}), 400

        # Validate ranges
        if not (-90 <= lat <= 90):
            return jsonify({"error": "Latitude must be between -90 and 90"}), 400

        if not (-180 <= lon <= 180):
            return jsonify({"error": "Longitude must be between -180 and 180"}), 400

        if radius <= 0:
            return jsonify({"error": "Radius must be greater than 0"}), 400

        if radius > 100000:  # 100km limit
            return jsonify({"error": "Radius too large (maximum 100km)"}), 400

        # Perform analysis
        result = get_analyzer().analyze_radius(lat, lon, radius)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500


@app.route('/api/info', methods=['GET'])
def info():
    """Get information about the loaded raster dataset."""
    try:
        raster_info = get_analyzer().get_raster_info()
        return jsonify(raster_info), 200
    except Exception as e:
        return jsonify({"error": f"Failed to get raster info: {str(e)}"}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    # Check if raster file exists
    if not os.path.exists(RASTER_PATH):
        print(f"ERROR: Raster file not found at {RASTER_PATH}")
        exit(1)

    # Initialize analyzer
    print("Loading raster dataset...")
    get_analyzer()
    print("Raster loaded successfully")
    print(f"Raster info: {get_analyzer().get_raster_info()}")

    # Run the app
    print("\nStarting Flask application...")
    print("Access the app at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)

"""Test script for the population analysis functionality."""

from geo_analysis import PopulationAnalyzer


def test_locations():
    """Test population analysis with various UK locations."""

    print("=" * 60)
    print("UK Population Radius Analysis - Test Script")
    print("=" * 60)

    # Initialize analyzer
    print("\nLoading raster dataset...")
    analyzer = PopulationAnalyzer('gbr_pop_2025_CN_100m_R2025A_v1.tif')
    print("Dataset loaded successfully")

    # Display raster info
    info = analyzer.get_raster_info()
    print(f"\nRaster CRS: {info['crs']}")
    print(f"Bounds: {info['bounds_wgs84']}")
    print(f"Resolution: {info['resolution']}")

    # Test locations
    test_cases = [
        ("London (City Center)", 51.5074, -0.1278, 5000),
        ("Manchester", 53.4808, -2.2426, 5000),
        ("Birmingham", 52.4862, -1.8904, 5000),
        ("Edinburgh", 55.9533, -3.1883, 5000),
        ("Bristol", 51.4545, -2.5879, 5000),
        ("Lake District (Rural)", 54.4609, -3.0886, 5000),
        ("London (1km radius)", 51.5074, -0.1278, 1000),
        ("London (10km radius)", 51.5074, -0.1278, 10000),
    ]

    print("\n" + "=" * 60)
    print("Test Results")
    print("=" * 60)

    for name, lat, lon, radius in test_cases:
        result = analyzer.analyze_radius(lat, lon, radius)
        density = result['population'] / result['area_km2'] if result['area_km2'] > 0 else 0

        print(f"\n{name}")
        print(f"  Location: ({lat}, {lon})")
        print(f"  Radius: {radius:,}m ({radius/1000:.1f}km)")
        print(f"  Population: {result['population']:,}")
        print(f"  Area: {result['area_km2']:.2f} km²")
        print(f"  Density: {density:.0f} people/km²")

        if 'error' in result:
            print(f"  Warning: {result['error']}")

    # Close analyzer
    analyzer.close()

    print("\n" + "=" * 60)
    print("All tests completed successfully")
    print("=" * 60)


if __name__ == '__main__':
    test_locations()

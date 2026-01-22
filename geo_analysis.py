import rasterio
from rasterio.mask import mask
from shapely.geometry import Point, mapping
from pyproj import Transformer
import numpy
from shapely.ops import transform



class PopulationAnalyzer:
    """Analyzes population data from a raster dataset within specified geographic areas."""

    def __init__(self, raster_path):
        """Initialize the analyzer with a population raster.

        Args:
            raster_path: Path to the population raster file (GeoTIFF)
        """
        self.raster_path = raster_path
        self.dataset = None
        self.raster_crs = None
        self.transformer_to_raster = None
        self.transformer_from_raster = None
        self._load_raster()

    def _load_raster(self):
        """Load the raster dataset and set up coordinate transformers."""
        self.dataset = rasterio.open(self.raster_path)
        self.raster_crs = self.dataset.crs

        # Create transformer from WGS84 (EPSG:4326) to raster CRS
        self.transformer_to_raster = Transformer.from_crs(
            "EPSG:4326",
            self.raster_crs,
            always_xy=True
        )

        # Create transformer from raster CRS back to WGS84
        self.transformer_from_raster = Transformer.from_crs(
            self.raster_crs,
            "EPSG:4326",
            always_xy=True
        )

    def analyze_radius(self, lat, lon, radius_meters):
        """Calculate population within a circular area.

        Args:
            lat: Latitude in decimal degrees (WGS84)
            lon: Longitude in decimal degrees (WGS84)
            radius_meters: Radius in meters

        Returns:
            dict: Dictionary containing:
                - population: Total population count
                - area_km2: Area of the circle in square kilometers
                - center_lat: Input latitude
                - center_lon: Input longitude
                - radius_meters: Input radius
        """
        # For accurate distance-based buffering, we need to work in a projected CRS
        # Transform to British National Grid (EPSG:27700) for buffering
        transformer_to_bng = Transformer.from_crs(
            "EPSG:4326",
            "EPSG:27700",
            always_xy=True
        )
        transformer_from_bng = Transformer.from_crs(
            "EPSG:27700",
            "EPSG:4326",
            always_xy=True
        )

        # Transform to BNG for accurate buffering
        x_bng, y_bng = transformer_to_bng.transform(lon, lat)

        # Create point and buffer in BNG (meters)
        point_bng = Point(x_bng, y_bng)
        circle_bng = point_bng.buffer(radius_meters)

        # Transform the circle back to WGS84 to match the raster CRS
        # We need to densify the circle boundary first for accurate transformation
        circle_wgs84 = transform(
            lambda x, y: transformer_from_bng.transform(x, y),
            circle_bng
        )

        # Mask the raster with the circle
        try:
            masked_array, masked_transform = mask(
                self.dataset,
                [mapping(circle_wgs84)],
                crop=True,
                all_touched=False,
                filled=True
            )

            # Extract population values (first band)
            population_data = masked_array[0]

            # Handle nodata values
            if self.dataset.nodata is not None:
                population_data = numpy.where(
                    population_data == self.dataset.nodata,
                    0,
                    population_data
                )

            # Replace negative values and NaN with 0
            population_data = numpy.where(population_data < 0, 0, population_data)
            population_data = numpy.nan_to_num(population_data, nan=0.0)

            # Calculate total population
            total_population = float(numpy.sum(population_data))

            # Calculate area
            area_km2 = (numpy.pi * radius_meters ** 2) / 1_000_000

            return {
                "population": round(total_population),
                "area_km2": round(area_km2, 2),
                "center_lat": lat,
                "center_lon": lon,
                "radius_meters": radius_meters
            }

        except ValueError as e:
            # Handle cases where circle is outside raster bounds
            return {
                "population": 0,
                "area_km2": round((numpy.pi * radius_meters ** 2) / 1_000_000, 2),
                "center_lat": lat,
                "center_lon": lon,
                "radius_meters": radius_meters,
                "error": f"Location may be outside data bounds: {str(e)}"
            }

    def get_raster_info(self):
        """Get information about the loaded raster dataset.

        Returns:
            dict: Raster metadata including CRS, bounds, resolution
        """
        bounds = self.dataset.bounds

        # Transform bounds to WGS84 for display
        left_lon, bottom_lat = self.transformer_from_raster.transform(bounds.left, bounds.bottom)
        right_lon, top_lat = self.transformer_from_raster.transform(bounds.right, bounds.top)

        return {
            "crs": str(self.raster_crs),
            "bounds_wgs84": {
                "west": round(left_lon, 4),
                "south": round(bottom_lat, 4),
                "east": round(right_lon, 4),
                "north": round(top_lat, 4)
            },
            "width": self.dataset.width,
            "height": self.dataset.height,
            "resolution": self.dataset.res
        }

    def close(self):
        """Close the raster dataset."""
        if self.dataset:
            self.dataset.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

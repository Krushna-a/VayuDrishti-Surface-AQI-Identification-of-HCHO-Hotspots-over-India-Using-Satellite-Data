"""
src/hcho
========
HCHO (Formaldehyde) Hotspot Identification & Geospatial Intelligence Module.

Provides:
- Stage 3B.1: Sentinel-5P / TROPOMI HCHO data ingestion, quality filtering, and spatial gridding.
- Stage 3B.2: Location and season-specific statistical Z-score anomaly detection.
- Stage 3B.3: Density-Based Spatial Clustering of Applications with Noise (DBSCAN) with Haversine distance.
- Stage 3B.4: Fire Radiative Power (FRP) lag cross-correlation and backward trajectory wind advection analysis.
"""

from src.hcho.hcho_processor import (
    HCHODataProcessor,
    HCHOAnomalyDetector,
    HCHOHotspotClusterer,
    FRPAnalyzer,
    TrajectoryAnalyzer
)

__all__ = [
    "HCHODataProcessor",
    "HCHOAnomalyDetector",
    "HCHOHotspotClusterer",
    "FRPAnalyzer",
    "TrajectoryAnalyzer"
]

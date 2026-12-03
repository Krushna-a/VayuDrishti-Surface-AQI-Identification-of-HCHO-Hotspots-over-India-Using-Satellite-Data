"""
aqi_calculator.py
=================
Implementation of official Central Pollution Control Board (CPCB) National
Air Quality Index (AQI) calculation based on standard breakpoints, sub-indices,
and data sufficiency rules (CPCB 2014 Protocol).
"""

from typing import Dict, Optional, Tuple
import numpy as np
import pandas as pd

# CPCB AQI Breakpoint tables: (B_low, B_high, I_low, I_high)
BREAKPOINTS = {
    "PM2.5": [
        (0.0, 30.0, 0, 50),
        (30.1, 60.0, 51, 100),
        (60.1, 90.0, 101, 200),
        (90.1, 120.0, 201, 300),
        (120.1, 250.0, 301, 400),
        (250.1, 500.0, 401, 500),
    ],
    "PM10": [
        (0.0, 50.0, 0, 50),
        (50.1, 100.0, 51, 100),
        (100.1, 250.0, 101, 200),
        (250.1, 350.0, 201, 300),
        (350.1, 430.0, 301, 400),
        (430.1, 600.0, 401, 500),
    ],
    "NO2": [
        (0.0, 40.0, 0, 50),
        (40.1, 80.0, 51, 100),
        (80.1, 180.0, 101, 200),
        (180.1, 280.0, 201, 300),
        (280.1, 400.0, 301, 400),
        (400.1, 600.0, 401, 500),
    ],
    "SO2": [
        (0.0, 40.0, 0, 50),
        (40.1, 80.0, 51, 100),
        (80.1, 380.0, 101, 200),
        (380.1, 800.0, 201, 300),
        (800.1, 1600.0, 301, 400),
        (1600.1, 2000.0, 401, 500),
    ],
    "CO": [
        (0.0, 1.0, 0, 50),
        (1.01, 2.0, 51, 100),
        (2.01, 10.0, 101, 200),
        (10.01, 17.0, 201, 300),
        (17.01, 34.0, 301, 400),
        (34.01, 50.0, 401, 500),
    ],
    "O3": [
        (0.0, 50.0, 0, 50),
        (50.1, 100.0, 51, 100),
        (100.1, 168.0, 101, 200),
        (168.1, 208.0, 201, 300),
        (208.1, 748.0, 301, 400),
        (748.1, 1000.0, 401, 500),
    ],
    "NH3": [
        (0.0, 200.0, 0, 50),
        (200.1, 400.0, 51, 100),
        (401.1, 800.0, 101, 200),
        (801.1, 1200.0, 201, 300),
        (1201.1, 1800.0, 301, 400),
        (1801.1, 2000.0, 401, 500),
    ],
}


def get_aqi_category(aqi_val: float) -> str:
    """Map numeric AQI to standard CPCB color/health category."""
    if np.isnan(aqi_val) or aqi_val is None:
        return "Unknown"
    if aqi_val <= 50:
        return "Good"
    if aqi_val <= 100:
        return "Satisfactory"
    if aqi_val <= 200:
        return "Moderate"
    if aqi_val <= 300:
        return "Poor"
    if aqi_val <= 400:
        return "Very Poor"
    return "Severe"


def calculate_sub_index(pollutant: str, conc: float) -> Optional[float]:
    """Calculate sub-index for a single pollutant concentration."""
    if conc is None or np.isnan(conc) or conc < 0:
        return None
    if pollutant not in BREAKPOINTS:
        return None

    ranges = BREAKPOINTS[pollutant]
    for b_low, b_high, i_low, i_high in ranges:
        if b_low <= conc <= b_high:
            sub = i_low + ((i_high - i_low) / (b_high - b_low)) * (conc - b_low)
            return round(sub, 1)

    # Exceeds max breakpoint (severe saturation)
    if conc > ranges[-1][1]:
        return 500.0

    return None


def calculate_overall_aqi(pollutant_concs: Dict[str, float]) -> Tuple[Optional[float], Optional[str], Optional[str]]:
    """
    Calculate overall official CPCB AQI.
    
    Data Sufficiency Criteria:
    - Minimum 3 pollutants must be present.
    - At least one must be PM2.5 or PM10.
    
    Returns:
    (aqi_value, aqi_category, prominent_pollutant)
    """
    sub_indices = {}
    for p, val in pollutant_concs.items():
        if val is not None and not np.isnan(val):
            sub = calculate_sub_index(p, val)
            if sub is not None:
                sub_indices[p] = sub

    # Check minimum 3 criteria
    if len(sub_indices) < 3:
        return None, None, None

    # Check particulate requirement
    if "PM2.5" not in sub_indices and "PM10" not in sub_indices:
        return None, None, None

    # Overall AQI is the maximum sub-index
    prominent_pollutant = max(sub_indices, key=sub_indices.get)
    overall_aqi = round(sub_indices[prominent_pollutant], 0)
    category = get_aqi_category(overall_aqi)

    return overall_aqi, category, prominent_pollutant

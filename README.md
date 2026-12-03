# VayuDrishti: Air Quality Intelligence Platform

## Development of Surface Air Quality Index and Identification of Formaldehyde Hotspots over India Using Satellite Data

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.0%2B-orange)](https://www.tensorflow.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-1.0%2B-red)](https://pytorch.org/)

## Overview

**VayuDrishti** is an integrated environmental intelligence platform that combines satellite remote sensing, machine learning, and geospatial analysis to monitor air quality across India. The system addresses two complementary environmental monitoring challenges:

1. **Surface-level AQI prediction** using multi-source satellite, meteorological, and contextual data
2. **HCHO hotspot identification** through statistical anomaly detection and atmospheric source attribution

This project was developed at the **Vishwakarma Institute of Technology, Pune** as part of research in applying AI and satellite data for environmental monitoring.

## Key Features

### Air Quality Index (AQI) Prediction
- **Multi-source data integration**: INSAT-3D AOD, Sentinel-5P TROPOMI trace gases, ERA5 meteorology
- **Hybrid CNN-LSTM architecture** for spatial-temporal learning
- **Tree-based models**: Random Forest, XGBoost, HistGradientBoosting
- **Uncertainty quantification** using Monte Carlo Dropout
- **Seasonal spatial mapping** at 0.1° × 0.1° resolution (26,001 grid cells)

### HCHO Hotspot Analysis
- **Statistical anomaly detection** using Z-score methodology
- **DBSCAN spatial clustering** for hotspot identification
- **FRP-HCHO correlation analysis** for biomass burning investigation
- **HYSPLIT backward trajectories** for source attribution
- **WCWT analysis** for potential source region identification

## Project Architecture

```
├── data/
│   ├── raw/                    # Raw satellite and ground data
│   │   ├── cpcb/              # Ground monitoring station data
│   │   └── existing_datasets/
│   └── processed/             # Preprocessed and aligned datasets
│       └── hcho/
├── dashboard/                  # Interactive visualization platform
│   ├── app.py                 # Main dashboard application
│   └── live_city_section.py   # City-level monitoring
├── experiments/
│   └── phase7/                # Model experiments and comparisons
│       ├── configs/
│       ├── metrics/
│       └── models/
├── models/                     # Trained models and feature metadata
├── notebooks/                  # Analysis and development notebooks
├── reports/                    # Documentation and project reports
└── scratch/                    # Development and testing scripts
```

## Results

### AQI Forecasting Performance

| Model | MAE (µg/m³) | RMSE (µg/m³) | R² | MAPE (%) | SMAPE (%) |
|-------|-------------|--------------|-----|----------|-----------|
| Persistence | 15.54 | 31.78 | 0.8694 | 30.32 | 26.98 |
| **HistGradientBoosting** | **13.47** | 26.83 | 0.9069 | 31.67 | **24.70** |
| Random Forest | 13.55 | **26.44** | **0.9096** | 33.75 | 25.34 |
| XGBoost | 14.01 | 27.77 | 0.9003 | 36.28 | 26.21 |
| CNN-LSTM | 14.72 | 27.67 | 0.9003 | 37.48 | 31.76 |

### Seasonal Spatial AQI Estimates

| Season | PM₂.₅ (µg/m³) | PM₁₀ (µg/m³) | Mean AQI |
|--------|---------------|--------------|----------|
| Winter (DJF) | 69.50 | 136.60 | 152.0 |
| Pre-Monsoon (MAM) | 40.32 | 105.83 | 105.0 |
| Monsoon (JJAS) | 23.06 | 62.87 | 64.4 |
| Post-Monsoon (ON) | 42.58 | 99.62 | 98.1 |

### HCHO Hotspot Analysis

- **National mean HCHO**: 86.7 µmol/m² (post-monsoon)
- **Peak HCHO value**: 247.7 µmol/m²
- **Anomalies detected**: 1,203 observations (Z ≥ 2.0)
- **Hotspot clusters**: 7 spatially coherent regions identified
- **FRP-HCHO correlation**: r = 0.9792 (Punjab agricultural fires, 1-day lag)

## Data Sources

| Dataset | Variable | Purpose | Source |
|---------|----------|---------|--------|
| INSAT-3D | AOD | Aerosol optical depth | MOSDAC |
| TROPOMI (Sentinel-5P) | NO₂, SO₂, CO, O₃, HCHO | Trace gas columns | ESA Copernicus |
| ERA5 | Meteorological variables | Atmospheric conditions | ECMWF |
| MODIS | NDVI/EVI | Vegetation information | NASA |
| LULC | Land-use classes | Environmental context | Multiple sources |
| DEM | Elevation | Topographic data | SRTM |
| Population | Population density | Socioeconomic context | WorldPop/GPW |
| CPCB | Ground observations | Training/validation | CPCB India |
| NASA FIRMS | FRP/fire observations | Biomass burning | NASA |

## Technology Stack

### Core Libraries
- **Python 3.8+**: Primary development language
- **NumPy, Pandas**: Data processing and manipulation
- **GeoPandas, Rasterio, xarray**: Geospatial data handling
- **Scikit-learn**: Machine learning algorithms
- **XGBoost**: Gradient boosting models
- **PyTorch**: Deep learning framework for CNN-LSTM

### Specialized Tools
- **Google Earth Engine**: Satellite data acquisition
- **HYSPLIT**: Atmospheric trajectory modeling
- **DBSCAN**: Density-based spatial clustering
- **Matplotlib, Plotly**: Visualization

## Installation

### Prerequisites
```bash
# Python 3.8 or higher
python --version

# Install uv (Python package manager)
# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Setup Instructions

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/ML-project.git
cd ML-project
```

2. **Create virtual environment**
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure data access**
- Set up Google Earth Engine credentials
- Configure CPCB data access
- Set ERA5 API credentials

5. **Run the dashboard**
```bash
cd dashboard
python app.py
```

## Usage

### Running AQI Predictions

```python
# Example: Hourly forecasting
from models import load_forecasting_model

model = load_forecasting_model('xgboost')
predictions = model.predict(features)
```

### HCHO Hotspot Detection

```python
# Example: Identify HCHO hotspots
from hcho_analysis import detect_anomalies, cluster_hotspots

anomalies = detect_anomalies(hcho_data, threshold=2.0)
clusters = cluster_hotspots(anomalies, eps=65, min_samples=6)
```

### Interactive Dashboard

Access the VayuDrishti dashboard for:
- Real-time AQI visualization
- Seasonal spatial maps
- HCHO hotspot explorer
- Uncertainty analysis
- FRP-HCHO correlation plots

## Key Notebooks

1. **03_phase2_data_verification.ipynb**: Data quality assessment
2. **09_station_hourly_feature_engineering.ipynb**: Feature creation
3. **16_phase5_baseline_models.ipynb**: Baseline model evaluation
4. **17_phase5_advanced_ml_models.ipynb**: Advanced ML implementations
5. **21_advanced_model_comparison.ipynb**: Comprehensive model comparison
6. **22_uncertainty_quantification.ipynb**: Uncertainty analysis
7. **23_india_spatial_aqi_mapping.ipynb**: Nationwide spatial mapping

## Methodology Highlights

### Multi-Source Feature Fusion
The framework integrates atmospheric, meteorological, and contextual features:

**X** = [X_atm, X_met, X_context, X_temporal]

Where:
- **X_atm**: [AOD, NO₂, SO₂, O₃, CO]
- **X_met**: Temperature, humidity, wind, precipitation, pressure
- **X_context**: [NDVI, LULC, Elevation, Population]

### CNN-LSTM Architecture
- **CNN layers**: Extract spatial patterns from neighboring grid cells
- **LSTM layers**: Capture temporal dependencies
- **Fully connected layers**: Generate final predictions

### Uncertainty Estimation
Monte Carlo Dropout generates multiple stochastic predictions to estimate predictive uncertainty and confidence intervals.

## Limitations and Future Work

### Current Limitations
- Spatial validation limited to 13 benchmark monitoring stations
- Uncertainty intervals require improved calibration (PICP: 49.22%)
- HCHO source attribution remains exploratory
- Model estimates rather than direct measurements for all grid cells

### Future Directions
1. **Expand monitoring network** for better geographical coverage
2. **Improve uncertainty calibration** for reliable prediction intervals
3. **Incorporate additional satellite products** (e.g., MODIS, VIIRS)
4. **Develop real-time forecasting** with operational deployment
5. **Integrate emission inventories** for source validation
6. **Enhanced atmospheric transport modeling** for HCHO attribution
7. **Mobile app development** for public access

## Contributing

We welcome contributions! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Team

**Project Guide:**
- Dr. Ratna Patil, Department of AI & Data Science, VIT Pune

**Development Team:**
- Krushna Boinwad
- Chaitanya Dahake
- Swarup Bhandalkar
- Sarthak Dakhole
- Harsh Chendwankar

**Institution:**  
Vishwakarma Institute of Technology, Pune, India

## License

This project is developed for academic research purposes. Please cite our work if you use this code or methodology.

## Citation

If you use this work in your research, please cite:

```bibtex
@inproceedings{vayudrishti2024,
  title={Development of Surface Air Quality Index and Identification of Formaldehyde Hotspots over India Using Satellite Data},
  author={Patil, Ratna and Dahake, Chaitanya and Boinwad, Krushna and Bhandalkar, Swarup and Dakhole, Sarthak and Chendwankar, Harsh},
  booktitle={IEEE Conference},
  year={2024},
  organization={Vishwakarma Institute of Technology}
}
```

## Acknowledgments

- Central Pollution Control Board (CPCB) for ground monitoring data
- ESA Copernicus Programme for Sentinel-5P TROPOMI data
- NASA for MODIS, FIRMS, and other satellite products
- ECMWF for ERA5 reanalysis data
- ISRO MOSDAC for INSAT-3D data
- All open-source library contributors

## Contact

For questions, suggestions, or collaboration opportunities:

- **Email**: [your-email@vit.edu]
- **Project Link**: [https://github.com/yourusername/ML-project](https://github.com/yourusername/ML-project)

---

**Note**: This is a research prototype. Predictions should be validated against official monitoring sources before use in operational decision-making.

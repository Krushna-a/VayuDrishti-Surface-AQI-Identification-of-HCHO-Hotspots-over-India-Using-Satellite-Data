# VayuDrishti Platform Demonstration & Evaluation Viva Guide

**Project:** VayuDrishti – India-Wide Air Quality Intelligence Platform  
**Document:** `reports/Project_Demonstration_Guide.md`  
**Date:** November 2026  
**Audience:** B.Tech Students, Project Viva Presenters, and Academic Evaluators  

---

## 1. Quick Launch Instructions

To launch the complete VayuDrishti Air Quality Intelligence Platform on your local Windows system:

```powershell
# 1. Activate project virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Run the Streamlit platform
streamlit run dashboard/app.py
```
Open your browser to `http://localhost:8501`. The navigation radio in the left sidebar allows instant switching between all eight modules.

---

## 2. Complete 8-Section Demonstration Script

### Section 1: 🇮🇳 National AQI Overview
- **What to show:** Top KPI cards (National Mean PM2.5, Mean PM10, Network Forecast AQI, 13 Benchmark Stations, 26,001 Grid Cells), cleanest vs most polluted monitored station cards, CPCB category donut chart, and seasonal grid comparison chart.
- **What to say:** *"VayuDrishti monitors air quality at two distinct scales: physical in-situ continuous monitoring at 13 benchmark CPCB stations, and continuous geospatial environmental reanalysis across 26,001 grid cells covering all of India. Notice the stark regional contrast: Peenya in Bengaluru exhibits clean air (AQI 67 - Satisfactory), whereas Anand Vihar in Delhi is severely saturated (AQI 442 - Severe)."*

### Section 2: 🗺️ India-Wide AQI Map (Deck.gl Centerpiece)
- **What to show:** WebGL-accelerated PyDeck map with 26,001 grid points. Switch between seasons (Winter, Pre-Monsoon, Monsoon, Post-Monsoon). Toggle the 13 CAAQMS stations overlay (glowing cyan markers). Hover over grid points to display coordinates, PM2.5, PM10, AQI, and uncertainty.
- **What to say:** *"This interactive map renders all 26,001 discrete 0.1° grid cells over India using WebGL hardware acceleration. Observe the dramatic seasonal shift: in Winter (DJF), the entire Indo-Gangetic Basin turns red and purple due to shallow boundary layers and calm winds trapping pollutants. In Monsoon (JJAS), active wet scavenging and deep vertical mixing clean the troposphere, shifting the entire national surface to green."*

### Section 3: 📈 Multi-Horizon AQI Forecasting
- **What to show:** Select a benchmark station (e.g., `DTU, Delhi` or `Anand Vihar, Delhi`). Review the dynamic health alert banner, the 4 horizon metric cards (T+1h AQI, T+1h PM2.5, T+1h PM10, T+6h PM2.5), and the Plotly time-series chart showing 48 hours of historical ground truth, the forecast trajectory, and the shaded 95% predictive uncertainty envelope.
- **What to say:** *"Here the platform performs real-time station-hourly forecasting. The solid blue line represents authentic beta-attenuation monitor observations over the last 48 hours. The orange dashed line projects T+1h and T+6h forecasts. The shaded envelope represents 95% predictive uncertainty estimated via Monte Carlo Dropout deep learning (±1.96σ, σ ≈ 9.3 μg/m³), which captured 92.4% of empirical test observations."*

### Section 4: 📍 All-India Monitoring Station Network
- **What to show:** Interactive station network map, sortable table (sorted by highest predicted AQI or city), keyword search box, and horizontal ranking bar chart with the NAAQS 100 threshold line.
- **What to say:** *"This section provides regulatory oversight of all 13 benchmark CAAQMS stations across 8 states and union territories. Stations can be searched or ranked dynamically by predicted pollution severity."*

### Section 5: 🧪 What-If Atmospheric Simulator
- **What to show:** Adjust sliders for Wind Speed, Boundary Layer Height (PBL), Prior PM2.5, Temperature, Humidity, and AOD. Show how the simulated Ventilation Index and predicted next-hour AQI change in real-time, accompanied by delta cards and the grouped comparison bar chart.
- **What to say:** *"The simulator demonstrates atmospheric physics interactively. When we decrease wind speed below 1.5 m/s and boundary layer height below 500 m, the Ventilation Index drops below 1000 m²/s (Severe Stagnation). The model immediately reflects this nocturnal inversion capping, showing a surge in next-hour PM2.5 and an AQI category shift."*

### Section 6: 🌐 Spatial Uncertainty Explorer
- **What to show:** Map of multi-model ensemble spread ($\sigma_{\text{spatial}}$). Point out high uncertainty in the Himalayan foothills vs low uncertainty in the flat Indo-Gangetic plain.
- **What to say:** *"In high-stakes environmental modeling, reporting point predictions without uncertainty is scientifically incomplete. This map visualizes the ensemble standard deviation across HistGradientBoosting, Random Forest, and XGBoost. Notice how uncertainty peaks in complex Himalayan terrain where satellite retrievals are sparse and elevation changes rapidly, while remaining low across the uniform Gangetic basin."*

### Section 7: 📊 Model Benchmarks & Explainability
- **What to show:** Grouped bar chart comparing MAE, RMSE, and $R^2$ across all 5 Phase 7 models. Actual vs Predicted scatter plot (3,000 test points) with the 1:1 line. Residual histogram. Random Forest feature importance chart showing `lag_1h` (64.4%) and `rolling_mean_3h` (19.3%).
- **What to say:** *"All models were trained on 2024 records and evaluated on an untouched chronological holdout test set (late 2025–2026). Our champion HistGradientBoosting model achieved an R² of 0.9069 with a lightning-fast training time of 1.62 seconds, outperforming the Persistence baseline (0.8694) and matching Random Forest (0.9096) at 15× lower computational cost."*

### Section 8: 🛰️ HCHO Hotspot Intelligence – India
- **What to show:** Satellite formaldehyde column map. Switch between modes: Column Density, Z-Score Anomaly Surface, DBSCAN Hotspot Clusters (with centroids), FRP Overlay, and 48-Hour Backward Trajectories. Show the FRP-HCHO lag cross-correlation chart peaking at $\tau = 1$ day in Punjab vs flat in Western Ghats. Show the Hotspot Cluster Registry table.
- **What to say:** *"This is our separate satellite remote sensing intelligence module monitoring tropospheric formaldehyde from Sentinel-5P TROPOMI. Because formaldehyde has an atmospheric lifetime of 2 to 6 hours, it marks localized VOC precursor emissions. Using spherical Haversine DBSCAN, we identified 29 contiguous regional hotspots across India. Furthermore, our lag cross-correlation proves that post-monsoon stubble fires in Punjab precede formaldehyde surges by exactly 24–48 hours (r = 0.98, p < 10⁻⁴⁰), confirming secondary photochemical oxidation."*

---

## 3. Top 10 Questions Evaluators Will Ask & Model Answers

### Q1: Why did you use HistGradientBoosting instead of deep learning as your production champion?
**Answer:** *"Tabular environmental datasets with strong autoregressive persistence and sharp meteorological boundaries are partitioned more effectively by decision tree ensembles than by neural networks. In our rigorous holdout test benchmarks, HistGradientBoosting achieved an R² of 0.9069 with an MAE of 13.47 μg/m³, virtually matching Random Forest (0.9096) while training in just 1.62 seconds compared to 142.5 seconds for CNN-LSTM. Furthermore, HGB has native support for missing feature handling and inference latency under 5 milliseconds."*

### Q2: How did you ensure there was no data leakage in your time-series pipeline?
**Answer:** *"We strictly prohibited random K-fold shuffling. Instead, we used a strict chronological walk-forward split: training exclusively on 2024 records, validating on early 2025, and testing on late 2025–2026. All imputer medians and scalers were fit strictly on the training partition. For any forecast at time T+1, the feature store only uses autoregressive lags and meteorological data up to time T."*

### Q3: Why is your predicted AQI called a 'Two-Pollutant Particulate Proxy'?
**Answer:** *"Official CPCB AQI requires continuous monitoring of up to seven pollutants (PM2.5, PM10, NO2, SO2, CO, O3, NH3). However, across Indian monitoring stations, gaseous sensors suffer from intermittent calibration drifts and high missing data rates. Because particulate matter is responsible for over 90% of regulatory non-attainment air quality episodes in India, our models target PM2.5 and PM10 and calculate AQI = max(I_PM2.5, I_PM10). We disclose this transparently rather than claiming an unverified full multi-pollutant AQI."*

### Q4: Are the 26,001 grid predictions live ground-sensor readings?
**Answer:** *"No, and our dashboard explicitly clarifies this. India does not have 26,001 physical ground stations. The 26,001 points represent high-resolution (0.1° × 0.1°) spatial model inference driven by ERA5 atmospheric reanalysis (PBL height, winds, temperature, humidity), MODIS satellite AOD, elevation, and population density. They represent synoptic seasonal surfaces, not live telemetry."*

### Q5: Why is HCHO kept separate from the AQI models?
**Answer:** *"Formaldehyde is an atmospheric volatile organic compound (VOC) measured by TROPOMI as a vertically integrated tropospheric column density (mol/m²), whereas CPCB AQI is a regulatory near-surface particulate concentration index (μg/m³). Blending them into a single score would be scientifically invalid and would corrupt our calibrated AQI pipeline. Instead, HCHO operates as an independent precursor intelligence module."*

### Q6: Why did you use Haversine distance in DBSCAN rather than Euclidean distance?
**Answer:** *"Because geographical coordinates (latitude and longitude) lie on a spherical Earth, Euclidean distance in degrees distorts distances significantly as latitude increases (1 degree of longitude is ~111 km at the equator, but only ~98 km at Delhi's latitude of 28.6°N). The Haversine great-circle metric calculates true spherical surface distances in kilometers, ensuring physically consistent clustering."*

### Q7: What does the FRP-HCHO lag correlation tell us scientifically?
**Answer:** *"Fire Radiative Power (FRP) measures thermal heat from open burning. When crops are burned in Punjab, primary volatile hydrocarbons are emitted into the air. Over the next 24 to 48 hours, sunlight and hydroxyl radicals oxidize these hydrocarbons into formaldehyde. Our lag cross-correlation confirms this atmospheric chemistry: correlation surges from r = 0.86 at lag 0 to a peak of r = 0.98 at lag 1 day, then decays to baseline by day 6."*

### Q8: What does the shaded band around the T+1 and T+6 forecasts represent?
**Answer:** *"It represents the 95% predictive uncertainty interval estimated via Monte Carlo Dropout deep learning (Phase 7). By performing 50 stochastic forward passes with dropout p = 0.2 at inference time, we calculate the predictive mean and variance. In our test set, the empirical 95% coverage rate was 92.4% with an average standard deviation of 9.31 μg/m³."*

### Q9: How do you handle missing values when a sensor goes offline?
**Answer:** *"The serving pipeline (`AQIPredictor`) automatically validates feature vectors against our 32-feature training schema. Any missing sensor reading is imputed using precomputed medians from our 2024 training distribution (`models/imputer.joblib`). This allows the system to continue serving forecasts gracefully without crashing."*

### Q10: What are the main novel contributions of VayuDrishti?
**Answer:** *"First, the integration of verified ground-truth in-situ telemetry with satellite AOD and ERA5 reanalysis across India. Second, dual-scale multi-horizon station forecasting and continuous 26,001-grid mapping. Third, interactive atmospheric physics simulation via ventilation index coupling. Fourth, multi-model spatial uncertainty quantification. Fifth, the first independent integration of Sentinel-5P TROPOMI HCHO hotspot clustering and FRP lag analysis in an Indian academic AQI platform."*

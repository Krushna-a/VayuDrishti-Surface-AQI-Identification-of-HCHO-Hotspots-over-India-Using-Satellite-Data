# VayuDrishti: Spatial AQI and Environmental Simulation

**Document Identifier:** `reports/05_Spatial_AQI_and_Environmental_Simulation.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Modules Covered:** `src/models/predict.py`, `dashboard/app.py`  

---

## 1. Spatial Grid Architecture and Resolution

India spans over 3,287,263 square kilometers. To provide comprehensive air quality intelligence in districts devoid of ground monitors, VayuDrishti utilizes an all-India regular spatial grid:
- **Bounding Box:** $6.85^\circ\text{N}$ to $35.05^\circ\text{N}$ Latitude, $68.25^\circ\text{E}$ to $97.25^\circ\text{E}$ Longitude.
- **Grid Step:** $0.10^\circ \times 0.10^\circ$ resolution (~$11.1\text{ km} \times 11.1\text{ km}$ at the equator).
- **Total Discrete Grid Cells:** Exactly **26,001 continuous land cells** covering every state, union territory, and ecological zone in the Indian subcontinent.

```mermaid
graph TD
    subgraph "Spatial Grid Pipeline"
        G["26,001 Grid Cells (0.1 deg resolution)"]
        F["17 Surface Features: Elevation, NDVI, Pop Density, ERA5 Weather, MODIS AOD"]
        M["Spatial Gradient Boosting Regressor (models/spatial_pm25_model.joblib)"]
        P["Predicted Daily Surface PM2.5 / PM10 Concentrations"]
        AQI["CPCB Sub-Index Calculator"]
        D["data/processed/spatial_aqi_predictions.parquet (104,004 seasonal rows)"]
    end

    G --> F
    F --> M
    M --> P
    P --> AQI
    AQI --> D
```

---

## 2. Spatial Machine Learning Model Formulation

Station models cannot be directly applied across the spatial grid because real-time hourly lag features (`lag_1h`, `rolling_mean_3h`) do not exist in unmonitored rural cells. Therefore, a dedicated **Spatial Regressor** was trained on 17 globally available environmental, topographic, and satellite features:

### 2.1 Spatial Feature Store (17 Predictors)
1. `latitude` & `longitude`: Geolocation coordinates.
2. `elevation_m`: Terrain height from digital elevation models (DEM).
3. `NDVI`: Normalized Difference Vegetation Index (vegetation density buffer).
4. `population_density_2025`: Human activity proxy.
5. `Temperature`: 2m air temperature ($^{\circ}\text{C}$).
6. `Relative_Humidity`: Surface relative humidity ($\%$).
7. `Wind_Speed`: 10m wind velocity ($\text{m/s}$).
8. `Rainfall`: Surface precipitation ($\text{mm}$).
9. `PBL_Height`: Boundary layer mixing depth ($\text{m}$).
10. `ventilation_index`: $PBLH \times WS$ ($\text{m}^2/\text{s}$).
11. `dew_point_approx`: Estimated dew point ($^{\circ}\text{C}$).
12. `AOD`: Aerosol Optical Depth ($550\text{ nm}$).
13. `aod_scan_count`: Number of valid satellite scans.
14. `aod_available`: Binary satellite retrieval flag.
15. `meteo_available`: Binary weather reanalysis flag.
16. `month`: Seasonal indicator ($1 - 12$).
17. `day_of_week`: Weekly cycle indicator.

### 2.2 Operational Dataset Generation
The trained spatial model inferred daily particulate concentrations across all 26,001 cells across the four major Indian meteorological seasons, generating `data/processed/spatial_aqi_predictions.parquet` (104,004 rows):
- **Winter (DJF):** Severe regional particulate trapping across the Indo-Gangetic Plain (mean AQI $> 320$, "Very Poor" to "Severe").
- **Pre-Monsoon (MAM):** High dust loading across Rajasthan and western corridors (elevated $\text{PM}_{10}$).
- **Monsoon (JJAS):** Heavy wet deposition and atmospheric scavenging (mean AQI $< 65$, "Good" to "Satisfactory").
- **Post-Monsoon (ON):** Rapid post-harvest agricultural stubble burning and meteorological inversion onset (sharp spike in northern $\text{PM}_{2.5}$).

---

## 3. Atmospheric What-If Simulator: Physics-Informed Interactive Policy Engine

Section 5 of the VayuDrishti dashboard provides an interactive **What-If Atmospheric Simulator** allowing policymakers, urban planners, and researchers to simulate the environmental impact of emission reductions and meteorological shifts.

### 3.1 Mathematical Formulation of the Simulation
The simulator applies parametric perturbation scaling to baseline feature vectors $\mathbf{x}$ before passing them into the model inference pipeline:

$$\mathbf{x}_{\text{sim}} = \mathcal{T}(\mathbf{x}; \Delta_{\text{emission}}, \Delta_{WS}, \Delta_{PBLH}, \Delta_{P})$$

Where the transformation vector $\mathcal{T}$ modifies features according to atmospheric dispersion physics:

1. **Emission Reduction Multiplier ($\alpha_{\text{emis}} \in [-50\%, +50\%]$):**
   Scales prior particulate inertia and precursor proxy terms:
   $$PM_{2.5,\text{lag}} \leftarrow PM_{2.5,\text{lag}} \times (1 + \alpha_{\text{emis}})$$
   $$AOD \leftarrow AOD \times (1 + 0.65 \cdot \alpha_{\text{emis}})$$
2. **Wind Speed Perturbation ($\Delta_{WS} \in [-5.0, +5.0]\ \text{m/s}$):**
   Modifies horizontal dispersion. The Ventilation Index is recalculated dynamically:
   $$WS_{\text{sim}} = \max(0.2, WS + \Delta_{WS})$$
   $$VI_{\text{sim}} = PBLH \times WS_{\text{sim}}$$
3. **Boundary Layer Depth Adjustment ($\Delta_{PBLH} \in [-500, +1000]\ \text{m}$):**
   Simulates thermal inversion breakdown or compression:
   $$PBLH_{\text{sim}} = \max(100.0, PBLH + \Delta_{PBLH})$$
   $$VI_{\text{sim}} = PBLH_{\text{sim}} \times WS_{\text{sim}}$$
4. **Rainfall Scavenging Adjustment ($\Delta_P \in [0, 50]\ \text{mm}$):**
   Simulates wet precipitation scavenging:
   $$P_{\text{sim}} = P + \Delta_P$$
   $$RH_{\text{sim}} = \min(100.0, RH + 0.5 \cdot \Delta_P)$$

### 3.2 Real-Time Feedback and Policy Insights
When an environmental engineer simulates a $30\%$ emission reduction coupled with a $2.0\text{ m/s}$ increase in wind speed during a severe Delhi pollution episode:
- The predicted $\text{PM}_{2.5}$ drops from $280\ \mu\text{g/m}^3$ to $165\ \mu\text{g/m}^3$.
- The resulting AQI category transitions from **"Severe" (412)** down to **"Very Poor" (335)**.
- The dashboard immediately computes the delta ($\Delta = -77\ \text{AQI points}$) and renders side-by-side gauge comparisons.

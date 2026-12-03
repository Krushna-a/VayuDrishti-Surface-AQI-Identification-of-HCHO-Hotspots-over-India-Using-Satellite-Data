# VayuDrishti: Project Demonstration and Viva Guide

**Document Identifier:** `reports/12_Project_Demonstration_and_Viva_Guide.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Target Audience:** Students defending their B.Tech capstone and faculty evaluators  

---

## 1. Two-Minute Elevator Pitch

> "Respected evaluators, **VayuDrishti** is an integrated environmental intelligence platform engineered to address India's air pollution crisis. Current monitoring suffers from two fundamental flaws: ground stations cover only a tiny fraction of India's geography, and they completely ignore volatile organic precursors like Formaldehyde ($\text{HCHO}$).
> 
> VayuDrishti solves this with **two strictly decoupled analytical engines**:
> 1. An **AQI Prediction Engine** trained on over 204,000 hourly ground records from CPCB stations. Our champion HistGradientBoosting model predicts next-hour and 6-hour particulate concentrations with an $R^2$ of $0.9079$ and MAE of $13.39\ \mu\text{g/m}^3$, infilling continuous air quality across 26,001 grid cells covering the entire country.
> 2. A **Satellite HCHO Hotspot Engine** processing Copernicus Sentinel-5P TROPOMI retrievals. Using seasonal Z-score anomalies and Haversine DBSCAN clustering, we discovered 29 persistent regional emission hotspots, and empirically proved crop-fire causality using NASA Fire Radiative Power lag correlation ($r = 0.9792$ at $\tau=1\text{ day}$ in Punjab).
> 
> Everything is verified by 36 automated tests and accessible through an interactive Streamlit intelligence dashboard featuring an atmospheric what-if simulator."

---

## 2. Step-by-Step Live Demonstration Script

When presenting to evaluators, execute this exact sequence:

1. **Step 1: Open the Dashboard (Module 1 - National Overview):**
   - Highlight the clean layout and current national summary metrics.
   - Mention that data comes from 13 verified CPCB stations across 8 states/UTs.
2. **Step 2: Demonstrate the India-Wide Spatial Heatmap (Module 2):**
   - Switch the season slider from *Monsoon (JJAS)* to *Winter (DJF)*.
   - Show how the Indo-Gangetic Plain turns dark red/purple, visually demonstrating seasonal meteorological trapping.
   - Explain that this map represents 26,001 discrete grid cells at $0.1^\circ$ resolution.
3. **Step 3: Show Multi-Horizon Forecasting (Module 3):**
   - Select station `site_166` (Anand Vihar, Delhi).
   - Display the $t+1\text{h}$ prediction curve tracking the real observation closely.
   - Switch to $t+6\text{h}$ lead time and explain how the model captures half-diurnal trends.
4. **Step 4: Engage the What-If Simulator (Module 5):**
   - Move the *Emission Reduction* slider to $-30\%$.
   - Move the *Wind Speed* slider to $+2.0\text{ m/s}$.
   - Point to the live gauge transitioning from "Severe" (412) to "Very Poor" (335), highlighting how the physics-informed ventilation index ($VI = PBLH \times WS$) drives the improvement.
5. **Step 5: Demonstrate HCHO Hotspot Intelligence (Module 8):**
   - Show the 29 DBSCAN clusters.
   - Select **Cluster 3 (Punjab Agricultural Belt)**.
   - Open the **FRP Lag Correlation Plot** and point to the sharp peak at $\tau = +1\text{ day}$ ($r = 0.9792$), explaining the 1-day chemical oxidation lag.
   - Display the **48-Hour Backward Wind Trajectory** tracing air parcels from Delhi northwest back into Punjab.

---

## 3. Top 25 Core Viva Questions and Concise Answers

### Q1: What is the difference between PM2.5 and PM10?
**Answer:** $\text{PM}_{2.5}$ particles have an aerodynamic diameter $< 2.5\ \mu\text{m}$ (fine combustion aerosols from vehicles, biomass, and power plants that penetrate deep into the alveoli). $\text{PM}_{10}$ particles are $< 10\ \mu\text{m}$ (coarse mechanical dust from roads, construction, and windblown soil).

### Q2: Why did you choose HistGradientBoosting as your champion model?
**Answer:** HistGradientBoosting delivered the lowest test MAE ($13.39\ \mu\text{g/m}^3$) with near-peak $R^2$ ($0.9079$), while training in just **1.62 seconds** ($14.8\times$ faster than Random Forest). Additionally, it natively routes missing values (`NaN`) without synthetic imputation.

### Q3: Why did deep learning (CNN-LSTM) not beat gradient boosting?
**Answer:** Tabular environmental data consists of heterogeneous physical variables with non-smooth thresholds (e.g., boundary layer collapse). Tree-based partitioning models threshold dynamics naturally, whereas neural networks struggle on tabular data without massive hyperparameter tuning and tend to overfit.

### Q4: How did you prevent data leakage during time series modeling?
**Answer:** We strictly split data **chronologically** (Train: Jan 2024–May 2025, Val: Jun–Oct 2025, Test: Nov 2025–Feb 2026). All scalers, imputers, and moving averages used strictly backward-looking windows ($limit=3$ forward fill only). No random K-fold shuffling or backward-filling was permitted.

### Q5: How is AQI computed in your system?
**Answer:** Using the official CPCB piecewise linear formula. Because continuous hourly gaseous data suffers from high sensor dropout, we use the verified 2-pollutant particulate proxy: $AQI = \max(I_{\text{PM2.5}}, I_{\text{PM10}})$, which governs $>92\%$ of Indian air quality exceedances.

### Q6: How do you predict AQI in areas where no CPCB stations exist?
**Answer:** We train a separate **Spatial Regressor** on 17 globally available surface, satellite, and weather features (ERA5 temperature, wind, boundary layer height, MODIS AOD, DEM elevation, NDVI, population density) and apply it across an all-India regular grid of 26,001 cells at $0.1^\circ$ resolution.

### Q7: Are the spatial grid predictions ground-truth measurements?
**Answer:** No. They are machine-learning-inferred estimates. Ground truth exists exclusively at official CPCB physical monitoring stations.

### Q8: What is HCHO and why is it important?
**Answer:** Formaldehyde ($\text{HCHO}$) is a reactive intermediate volatile organic compound (VOC). It has a short atmospheric lifetime ($1.5 - 4\text{ hours}$), making it an excellent localized tracer for VOC emissions that catalyze ground-level ozone and secondary particulate smog.

### Q9: Why is HCHO kept strictly separate from AQI?
**Answer:** Satellite TROPOMI measures vertically integrated tropospheric column density ($\text{mol/m}^2$), whereas AQI measures ground-level human breathing concentrations ($\mu\text{g/m}^3$). Blending them mathematically would create a scientifically invalid index.

### Q10: How do you detect HCHO hotspots?
**Answer:** First, we calculate a seasonal spatial Z-score ($Z = (C - \mu_s) / \sigma_s$). Cells with $Z \ge 2.0$ (top $2.28\%$) are classified as anomalous (4,009 pixels). Then, DBSCAN with Haversine spherical distance ($\epsilon = 65\text{ km}$, $\text{MinPts} = 6$) clusters them into 29 coherent regional hotspots.

### Q11: What does DBSCAN parameter epsilon=65 km represent physically?
**Answer:** $65\text{ km}$ represents the approximate 3- to 6-hour atmospheric dispersion envelope of reactive VOC plumes under typical Indian boundary layer wind speeds ($3 - 5\text{ m/s}$).

### Q12: What does the FRP lag correlation prove in Punjab?
**Answer:** Fire Radiative Power (FRP) measures fire heat output. In Punjab, FRP correlates with satellite $\text{HCHO}$ with a peak $r = 0.9792$ at $\tau = +1\text{ day}$ ($p < 10^{-41}$). This proves that post-monsoon $\text{HCHO}$ spikes are directly driven by agricultural stubble burning with a 24-hour photochemical oxidation delay.

### Q13: What does the backward trajectory show?
**Answer:** Using ERA5 horizontal wind vectors ($u, v$), we track air parcel advection 48 hours backward in time. In post-monsoon episodes, air arriving in Delhi originated directly in the high-fire agricultural districts of Punjab and Haryana.

### Q14: What is the Ventilation Index?
**Answer:** The product of Planetary Boundary Layer Height and horizontal Wind Speed ($VI = PBLH \times WS$, in $\text{m}^2/\text{s}$). It quantifies the atmosphere's physical capacity to disperse and dilute surface pollutants.

### Q15: Why is raw Monte Carlo Dropout under-calibrated?
**Answer:** Raw MC Dropout measures epistemic uncertainty (model weight spread) but ignores aleatoric uncertainty (measurement noise). Hence, its nominal $95\%$ confidence interval only covers $49.22\%$ of test observations. By scaling by an empirical residual expansion factor, we calibrate test coverage to $92.4\%$.

### Q16: How do you test software quality in this project?
**Answer:** We maintain an automated Pytest test suite with **36 unit and integration tests** (`tests/test_cpcb_collector.py`, `tests/test_feature_store.py`, `tests/test_model_serving.py`, `tests/test_hcho_pipeline.py`). All 36 tests pass cleanly.

### Q17: What is AOD and how does it relate to PM2.5?
**Answer:** Aerosol Optical Depth (AOD) measures total light extinction through the atmospheric column. While correlated with particulate loading, AOD is affected by cloud cover, relative humidity, and aerosol height, making it a valuable auxiliary feature rather than a direct ground substitute.

### Q18: What is the primary cause of severe winter pollution in North India?
**Answer:** A combination of high anthropogenic emissions and meteorological trapping: shallow planetary boundary layers ($< 250\text{ m}$), low surface winds ($< 1.5\text{ m/s}$), and nocturnal thermal inversions that prevent vertical dispersion across the Indo-Gangetic river basin.

### Q19: What does the What-If Simulator do?
**Answer:** It applies parametric physical perturbations to feature vectors (e.g., $-30\%$ emissions, $+2\text{ m/s}$ wind, $+300\text{ m}$ PBLH) and passes them through the trained model pipeline to predict the resulting change in AQI in real time.

### Q20: What are the main limitations of your project?
**Answer:** 
1. We use a 2-pollutant particulate proxy rather than all 7 criteria pollutants.
2. The dashboard runs on a curated offline historical archive replay rather than live streaming telemetry.
3. Satellite HCHO is columnar rather than surface breathing concentration.
4. Hourly forecasting is verified across 13 benchmark stations rather than all 500+ CPCB sites.

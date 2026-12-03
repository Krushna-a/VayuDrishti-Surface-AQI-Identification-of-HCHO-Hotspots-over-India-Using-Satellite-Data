import os

def write_doc(rel_path, content):
    full_path = os.path.join(r"d:\Third Year\ML\Course Project\India_AQI_Prediction", rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Wrote {rel_path} ({len(content):,} characters)")

doc_16 = r"""# VayuDrishti: 32 Project Concepts Explained Simply

**Document Identifier:** `reports/16_Project_Concepts_Explained_Simply.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  
**Target Audience:** B.Tech Students, Junior Machine Learning Engineers, and Viva Examiners  
**Purpose:** Clear, intuitive, pedagogical explanation of the 32 fundamental atmospheric, mathematical, machine learning, and geospatial concepts underpinning VayuDrishti.

---

## Guide Structure
Each of the 32 concepts is explained using five standard facets:
1. **Simple Definition:** What it means in plain English without confusing jargon.
2. **Why It Matters:** Why environmental scientists and software engineers care about it.
3. **How We Used It:** Its exact implementation in VayuDrishti.
4. **Concrete Example:** A numerical or real-world analogy.
5. **Where It Appears:** Exact file paths, notebooks, or dashboard sections.

---

### 1. Air Quality Index (AQI)
- **Simple Definition:** A standardized number ranging from $0$ to $500$ that translates complex pollutant concentrations into an easily understood public health scale.
- **Why It Matters:** Raw numbers like "$85\ \mu\text{g/m}^3$ of $\text{PM}_{2.5}$" are confusing to citizens. An AQI of "$315$ (Very Poor)" immediately warns vulnerable people to stay indoors.
- **How We Used It:** We implemented the official Indian CPCB piecewise linear formula. In VayuDrishti, we calculate:
  $$AQI = \max(I_{\text{PM2.5}}, I_{\text{PM10}})$$
- **Concrete Example:** If $\text{PM}_{2.5}$ is $135\ \mu\text{g/m}^3$, its sub-index lands in the "Very Poor" range ($301 - 400$). If $\text{PM}_{10}$ gives a sub-index of $180$ ("Moderate"), the overall AQI is the maximum ($312$).
- **Where It Appears:** `src/models/predict.py`, `dashboard/app.py` (Modules 1, 2, 3, 5).

---

### 2. PM2.5 (Fine Particulate Matter)
- **Simple Definition:** Tiny airborne solid particles and liquid droplets that are $2.5$ micrometers or smaller in aerodynamic diameter—about $30$ times thinner than a human hair.
- **Why It Matters:** Because they are so small, they bypass nasal hairs, penetrate deep into lung alveoli, enter the bloodstream, and cause cardiovascular diseases, asthma, and lung cancer.
- **How We Used It:** It is our primary hourly prediction target. We predict $\text{PM}_{2.5}$ at $t+1\text{h}$ and $t+6\text{h}$ horizons.
- **Concrete Example:** Smoke emitted from vehicle tailpipes, coal power plants, and burning crop residue is almost entirely $\text{PM}_{2.5}$.
- **Where It Appears:** `models/champion_pm25_model.joblib`, `data/processed/station_hourly_feature_store.parquet`.

---

### 3. PM10 (Coarse Particulate Matter)
- **Simple Definition:** Inhalable airborne particles between $2.5$ and $10$ micrometers in diameter.
- **Why It Matters:** It irritates the eyes, nose, throat, and upper respiratory tract, worsening bronchitis and allergies.
- **How We Used It:** We trained a dedicated HistGradientBoosting model (`models/pm10_model.joblib`) to forecast next-hour $\text{PM}_{10}$ across monitoring stations.
- **Concrete Example:** Road dust kicked up by moving trucks, windblown desert sand, and dust from construction sites.
- **Where It Appears:** `src/models/train.py`, `data/processed/station_hourly_feature_store.parquet`.

---

### 4. Aerosol Optical Depth (AOD)
- **Simple Definition:** A measure of how much direct sunlight is scattered or absorbed by airborne particles across the entire vertical column from the ground to the top of the atmosphere.
- **Why It Matters:** Satellites cannot touch ground air; they measure light extinction. AOD provides continuous spatial coverage where ground monitors do not exist.
- **How We Used It:** Used as an auxiliary feature in both station hourly models and spatial grid models (sourced from MODIS Aqua/Terra and INSAT-3D).
- **Concrete Example:** An AOD value of $0.1$ indicates crystal-clear mountain sky. An AOD of $1.5$ indicates a dense, blinding blanket of smog over Delhi.
- **Where It Appears:** `data/raw/existing_datasets/AOD_India_2024_2026.parquet`, `src/features/feature_store.py`.

---

### 5. Formaldehyde (HCHO)
- **Simple Definition:** A simple organic chemical gas ($\text{CH}_2\text{O}$) formed when volatile organic compounds (VOCs) break down in sunlight.
- **Why It Matters:** It has a very short atmospheric lifespan ($1.5 - 4\text{ hours}$), making it a near-instant tracer for nearby VOC emissions that catalyze ozone and particulate smog.
- **How We Used It:** We built a dedicated satellite anomaly and hotspot detection engine (`src/hcho/`) to detect industrial, biogenic, and fire emission zones across India.
- **Concrete Example:** When farmers burn paddy stubble in Punjab, huge clouds of VOCs oxidize overnight, producing high satellite $\text{HCHO}$ columns the next afternoon.
- **Where It Appears:** `src/hcho/`, `data/processed/hcho/`, `dashboard/app.py` (Module 8).

---

### 6. TROPOMI (TROPOspheric Monitoring Instrument)
- **Simple Definition:** A state-of-the-art European satellite sensor flying on the Copernicus Sentinel-5 Precursor satellite that scans Earth's atmosphere daily.
- **Why It Matters:** It provides the highest spatial resolution ($3.5 \times 5.5\text{ km}$) for trace atmospheric gases like $\text{HCHO}$, $\text{NO}_2$, and $\text{SO}_2$.
- **How We Used It:** We processed Level-3 TROPOMI $\text{HCHO}$ retrievals with quality filtering ($\text{qa\_value} \ge 0.5$) across a 26,001-cell Indian grid.
- **Concrete Example:** The satellite crosses over India every afternoon at approximately 13:30 IST, capturing daytime photochemical pollution.
- **Where It Appears:** `src/hcho/hcho_processor.py`, `reports/07_HCHO_Data_Collection_and_Preprocessing.md`.

---

### 7. ERA5 Reanalysis
- **Simple Definition:** A comprehensive global atmospheric dataset produced by the European Centre for Medium-Range Weather Forecasts (ECMWF) combining physics simulations and weather observations.
- **Why It Matters:** Provides continuous, gridded weather variables (wind, temperature, humidity, boundary layer height) at hourly resolution everywhere on Earth.
- **How We Used It:** Ingested 24.3 million rows of ERA5 reanalysis to supply meteorological features to our machine learning models.
- **Concrete Example:** When we need wind speed at midnight over a remote village in Madhya Pradesh, ERA5 provides the verified historical value.
- **Where It Appears:** `data/raw/existing_datasets/Meteorological_2024_2026_Long.parquet`.

---

### 8. Central Pollution Control Board (CPCB)
- **Simple Definition:** India's statutory national environmental regulatory authority responsible for setting air quality standards and operating the National Air Quality Monitoring Programme.
- **Why It Matters:** CPCB operates Continuous Ambient Air Quality Monitoring Stations (CAAQMS) that provide the official ground-truth measurements in India.
- **How We Used It:** Collected and normalized 204,843 hourly ground observations across 13 benchmark stations in 8 states/UTs as our training ground truth.
- **Concrete Example:** The official AQI numbers seen on news channels and government billboards are issued by CPCB.
- **Where It Appears:** `src/data_collection/cpcb_collector.py`, `reports/02_AQI_Data_Collection_and_Preprocessing.md`.

---

### 9. Spatial Grid
- **Simple Definition:** Dividing a geographic region into regular, equal-sized square or rectangular boxes (cells) like a chess board.
- **Why It Matters:** It converts irregular, scattered observations into a uniform coordinate system suitable for machine learning inference and visualization.
- **How We Used It:** Partitioned India ($6.85^\circ\text{N} - 35.05^\circ\text{N}$, $68.25^\circ\text{E} - 97.25^\circ\text{E}$) into **26,001 grid cells** of $0.1^\circ \times 0.1^\circ$ (~$11.1\text{ km} \times 11.1\text{ km}$).
- **Concrete Example:** Every grid cell has a latitude and longitude center, elevation, population density, and seasonal air quality prediction.
- **Where It Appears:** `data/processed/spatial_aqi_predictions.parquet`, `dashboard/app.py` (Module 2).

---

### 10. Feature Engineering
- **Simple Definition:** The process of using domain knowledge to extract new, informative variables (features) from raw data to help machine learning models learn patterns faster and more accurately.
- **Why It Matters:** Raw timestamps and single sensor readings don't capture atmospheric inertia or diurnal cycles. Engineered features provide direct physical context.
- **How We Used It:** Created 32 distinct predictors, including autoregressive lags, rolling averages, cyclical sine/cosine encodings, and ventilation indices.
- **Concrete Example:** Converting timestamp `2025-11-15 08:00:00` into `sin_hour = sin(2π * 8 / 24) = 0.866` so the model understands 8 AM follows 7 AM smoothly.
- **Where It Appears:** `src/features/feature_store.py`, `reports/03_AQI_Feature_Engineering_and_Model_Training.md`.

---

### 11. Lag Features
- **Simple Definition:** Using the past values of a variable from previous time steps as input features to predict future values.
- **Why It Matters:** Air pollution exhibits strong physical inertia: if $\text{PM}_{2.5}$ was $250\ \mu\text{g/m}^3$ an hour ago, it will not suddenly drop to $10\ \mu\text{g/m}^3$ next hour unless a typhoon arrives.
- **How We Used It:** Built `lag_1h`, `lag_2h`, `lag_3h`, `lag_6h`, `lag_12h`, and `lag_24h` in the station feature store.
- **Concrete Example:** To predict $\text{PM}_{2.5}$ at 3:00 PM, `lag_1h` supplies the measured value from 2:00 PM.
- **Where It Appears:** `src/features/feature_store.py`, `models/feature_names.json`.

---

### 12. Rolling Averages (Moving Averages)
- **Simple Definition:** The average value of a variable calculated over a sliding window of recent time steps.
- **Why It Matters:** Sensor readings fluctuate with random momentary noise (e.g., a truck idling near the sensor for 2 minutes). Rolling averages smooth out high-frequency noise.
- **How We Used It:** Engineered `rolling_mean_3h`, `rolling_mean_6h`, and `rolling_mean_24h`.
- **Concrete Example:** `rolling_mean_3h` at 5:00 PM averages observations from 3:00 PM, 4:00 PM, and 5:00 PM.
- **Where It Appears:** `src/features/feature_store.py`.

---

### 13. Data Leakage
- **Simple Definition:** A fatal flaw in machine learning where information from the future or test set accidentally leaks into the training process, causing overly optimistic results that fail in real deployment.
- **Why It Matters:** A model with data leakage appears to have $99\%$ accuracy in testing, but completely fails when deployed on unseen data.
- **How We Used It (Prevention):** We split data strictly chronologically, fitted imputers/scalers only on training data, and forbade backward-filling ($bfill$).
- **Concrete Example:** If you predict today's pollution using tomorrow's average temperature, that is future data leakage.
- **Where It Appears:** `reports/data_leakage_audit.md`, `tests/test_feature_store.py`.

---

### 14. Ridge Regression (L2 Regularization)
- **Simple Definition:** A linear regression algorithm that adds a mathematical penalty proportional to the square of model weights ($\alpha \sum w_i^2$) to prevent individual weights from becoming excessively large.
- **Why It Matters:** Environmental lag features (`lag_1h`, `lag_2h`, `lag_3h`) are highly correlated (multicollinearity). Ordinary least squares produces wildly unstable weights without regularization.
- **How We Used It:** Serves as our regularized linear baseline ($R^2 = 0.7799$, MAE $13.84\ \mu\text{g/m}^3$).
- **Concrete Example:** Prevents the model from placing a weight of $+100$ on `lag_1h` and $-98$ on `lag_2h`.
- **Where It Appears:** `src/models/train.py`, `models/evaluation_summary.json`.

---

### 15. Random Forest Regressor
- **Simple Definition:** An ensemble learning method that trains dozens of independent decision trees on random subsets of data and features, averaging their individual predictions.
- **Why It Matters:** Highly robust against overfitting; models complex non-linear relationships without requiring feature normalization.
- **How We Used It:** Evaluated as an ensemble baseline (150 trees, test $R^2 = 0.9096$, test RMSE $26.44\ \mu\text{g/m}^3$).
- **Concrete Example:** Like asking 150 independent meteorologists for an estimate and taking their mathematical consensus.
- **Where It Appears:** `experiments/phase7/metrics/model_comparison_metrics.json`.

---

### 16. HistGradientBoostingRegressor
- **Simple Definition:** An advanced gradient boosted decision tree algorithm that groups continuous numbers into 256 discrete integer bins before building trees sequentially.
- **Why It Matters:** Operates over $10\times$ faster than standard gradient boosting, handles millions of samples effortlessly, and routes missing values (`NaN`) natively.
- **How We Used It:** **Champion Model for VayuDrishti** (test $R^2 = 0.9079$, test MAE $13.39\ \mu\text{g/m}^3$, training time $1.62\text{ s}$).
- **Concrete Example:** Instead of evaluating every decimal value of humidity between $40\%$ and $90\%$, it sorts them into 256 quick buckets, drastically speeding up split decisions.
- **Where It Appears:** `models/champion_pm25_model.joblib`, `src/models/predict.py`.

---

### 17. XGBoost (Extreme Gradient Boosting)
- **Simple Definition:** A high-performance open-source gradient boosting library that builds decision trees sequentially, with each tree correcting the residual errors of prior trees using second-order Taylor expansions.
- **Why It Matters:** One of the most successful algorithms in data science competitions for tabular data.
- **How We Used It:** Tuned with early stopping at round 83 (test $R^2 = 0.9003$, test MAE $14.01\ \mu\text{g/m}^3$).
- **Concrete Example:** Tree 1 predicts $100\ \mu\text{g/m}^3$. The actual is $120$ (error $+20$). Tree 2 is trained specifically to predict that $+20$ error.
- **Where It Appears:** `experiments/phase7/models/xgboost_pm25_phase7.json`.

---

### 18. CNN-LSTM Hybrid Neural Network
- **Simple Definition:** A deep learning model combining a 1D Convolutional Neural Network (to detect local spatial/temporal motifs) and a Long Short-Term Memory network (to track temporal sequences).
- **Why It Matters:** Capable of learning temporal dependencies in sequential data without explicit manual feature extraction.
- **How We Used It:** Evaluated as our deep learning benchmark (test $R^2 = 0.9003$, test MAE $14.72\ \mu\text{g/m}^3$, training time $37.89\text{ s}$).
- **Concrete Example:** Conv1D detects sudden morning traffic ramps, while LSTM remembers weather conditions over the preceding 24 hours.
- **Where It Appears:** `experiments/phase7/`, `notebooks/04_model_training_and_evaluation.ipynb`.

---

### 19. Mean Absolute Error (MAE)
- **Simple Definition:** The average of the absolute differences between predicted values and actual observed values:
  $$MAE = \frac{1}{N} \sum |y_i - \hat{y}_i|$$
- **Why It Matters:** It tells you in plain physical units how far off your predictions are on average.
- **How We Used It:** Primary evaluation metric. Champion model achieved test MAE of **$13.39\ \mu\text{g/m}^3$**.
- **Concrete Example:** If actual $\text{PM}_{2.5}$ is $150$ and the model predicts $163$, the absolute error is $13\ \mu\text{g/m}^3$.
- **Where It Appears:** `models/evaluation_summary.json`, `reports/04_AQI_Evaluation_and_Results.md`.

---

### 20. Root Mean Squared Error (RMSE)
- **Simple Definition:** The square root of the average of squared differences between predictions and actual observations:
  $$RMSE = \sqrt{\frac{1}{N} \sum (y_i - \hat{y}_i)^2}$$
- **Why It Matters:** Squaring errors penalizes large mistakes severely. An error of $40$ contributes 16 times more than an error of $10$.
- **How We Used It:** Champion model achieved test RMSE of **$26.67\ \mu\text{g/m}^3$**.
- **Concrete Example:** If a model predicts $50$ when actual is $200$, RMSE heavily penalizes this catastrophic miss.
- **Where It Appears:** `models/evaluation_summary.json`.

---

### 21. Coefficient of Determination (R²)
- **Simple Definition:** A statistical score between $-\infty$ and $1.0$ that measures the proportion of variance in the target variable explained by the model:
  $$R^2 = 1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$$
- **Why It Matters:** $R^2 = 1.0$ means perfect prediction. $R^2 = 0.0$ means the model performs no better than guessing the constant mean.
- **How We Used It:** Champion model achieved test $R^2 = \mathbf{0.9079}$, proving it captures $>90.7\%$ of pollution variance across seasons.
- **Concrete Example:** An $R^2$ of $0.90$ means $90\%$ of the pollution fluctuations are successfully captured by our predictors.
- **Where It Appears:** `models/evaluation_summary.json`.

---

### 22. Overfitting
- **Simple Definition:** When a machine learning model memorizes noise and quirks of the training data instead of learning generalizable real-world patterns.
- **Why It Matters:** An overfitted model scores $99\%$ in training but fails when real winter pollution strikes.
- **How We Used It (Prevention):** Applied $L_2$ regularization, limited tree depth (`max_depth=10`), enforced minimum leaf samples (`min_samples_leaf=20`), and evaluated strictly on future holdout data.
- **Concrete Example:** A student memorizing specific exam questions by heart instead of understanding the underlying mathematical formula.
- **Where It Appears:** `reports/03_AQI_Feature_Engineering_and_Model_Training.md`.

---

### 23. Chronological Validation (Time-Based Splitting)
- **Simple Definition:** Splitting data for training, validation, and testing strictly by calendar time (past $\to$ present $\to$ future) rather than shuffling rows randomly.
- **Why It Matters:** Real-world forecasting always predicts the future using the past. Random splitting leaks future data into the past.
- **How We Used It:** Train: Jan 2024–May 2025; Validation: Jun 2025–Oct 2025; Test Holdout: Nov 2025–Feb 2026.
- **Concrete Example:** Testing whether your model can predict winter 2025 smog having only ever seen data up to October 2025.
- **Where It Appears:** `src/models/train.py`, `reports/03_AQI_Feature_Engineering_and_Model_Training.md`.

---

### 24. Z-Score (Standardized Score)
- **Simple Definition:** The number of standard deviations a given observation lies above or below the mean:
  $$Z = \frac{x - \mu}{\sigma}$$
- **Why It Matters:** It normalizes different scales so you can identify statistically rare anomalies regardless of baseline units.
- **How We Used It:** Identified $\text{HCHO}$ anomalies by calculating seasonal spatial Z-scores across 26,001 grid cells; flagged cells with $Z \ge 2.0$ (4,009 anomalous pixels).
- **Concrete Example:** If average summer $\text{HCHO}$ is $70\ \mu\text{mol/m}^2$ with standard deviation $15$, a reading of $115$ has $Z = (115 - 70) / 15 = 3.0$ (a 1-in-1000 statistical outlier).
- **Where It Appears:** `src/hcho/anomaly_detector.py`, `reports/08_HCHO_Anomaly_and_Hotspot_Identification.md`.

---

### 25. DBSCAN (Density-Based Spatial Clustering of Applications with Noise)
- **Simple Definition:** An unsupervised clustering algorithm that discovers clusters of arbitrary shape based on spatial point density and discards isolated points as noise.
- **Why It Matters:** Real pollution plumes do not form neat geometric circles (like K-Means assumes); they form elongated, winding corridors following rivers, valleys, and highways.
- **How We Used It:** Clustered 4,009 anomalous $\text{HCHO}$ pixels into **29 regional hotspot clusters** ($\epsilon = 65\text{ km}$, $\text{MinPts} = 6$).
- **Concrete Example:** Groups adjacent burning agricultural fields in Punjab into one cluster, while discarding a lone industrial flare in Rajasthan as noise.
- **Where It Appears:** `src/hcho/hotspot_clusterer.py`, `data/processed/hcho/hcho_hotspot_clusters.parquet`.

---

### 26. Haversine Distance
- **Simple Definition:** The mathematical formula that calculates the true great-circle spherical distance between two points on the curved surface of a sphere given their latitudes and longitudes.
- **Why It Matters:** Flat Euclidean distance ($\sqrt{\Delta x^2 + \Delta y^2}$) causes severe distortion because meridians of longitude converge towards the poles.
- **How We Used It:** Used as the distance metric inside DBSCAN clustering and KD-Tree station-to-grid crosswalks ($R_{\text{earth}} \approx 6,371.0\text{ km}$).
- **Concrete Example:** Correctly calculates that $1^\circ$ of longitude in Srinagar ($34^\circ\text{N}$) is physically much narrower (~$92\text{ km}$) than $1^\circ$ of longitude in Kanyakumari ($8^\circ\text{N}$, ~$110\text{ km}$).
- **Where It Appears:** `src/hcho/hotspot_clusterer.py`, `tests/test_hcho_pipeline.py`.

---

### 27. Fire Radiative Power (FRP)
- **Simple Definition:** The rate of radiant heat energy emitted by an active fire, measured in Megawatts ($\text{MW}$) by satellite thermal infrared sensors.
- **Why It Matters:** Direct physical metric of fire combustion intensity and biomass consumption.
- **How We Used It:** Performed cross-lagged Pearson correlation against satellite $\text{HCHO}$ column densities across temporal offsets $\tau \in [-3, +3\text{ days}]$.
- **Concrete Example:** A massive stubble fire in Sangrur registers $250\text{ MW}$ of FRP on NASA VIIRS satellites.
- **Where It Appears:** `src/hcho/frp_analyzer.py`, `data/processed/hcho/frp_lag_analysis.parquet`.

---

### 28. HYSPLIT (Hybrid Single-Particle Lagrangian Integrated Trajectory)
- **Simple Definition:** A standard atmospheric science model used to trace where an air parcel came from (backward trajectory) or where it is going (forward trajectory) over time.
- **Why It Matters:** Essential for proving long-range transboundary transport of air pollution.
- **How We Used It:** We implemented kinematic backward advection trajectories using ERA5 horizontal wind vectors ($u, v$) to track 48-hour upwind air paths feeding pollution hotspots.
- **Concrete Example:** Proves that air arriving in Delhi on November 4 originated in crop-burning fields of Punjab two days earlier.
- **Where It Appears:** `src/hcho/trajectory_analyzer.py`, `data/processed/hcho/hcho_backward_trajectories.parquet`.

---

### 29. Monte Carlo Dropout
- **Simple Definition:** A technique where dropout layers in a neural network are left active during testing/inference, running multiple forward passes to estimate predictive uncertainty.
- **Why It Matters:** Converts a standard neural network into an approximate Bayesian model that provides a confidence interval instead of just a single number.
- **How We Used It:** Executed $T=50$ stochastic forward passes in our CNN-LSTM deep learning model to produce mean $\mu_{\text{MC}}$ and standard deviation $\sigma_{\text{MC}}$.
- **Concrete Example:** Pass 1 predicts $142$, Pass 2 predicts $158$, Pass 50 predicts $147$; the spread indicates model confidence.
- **Where It Appears:** `experiments/phase7/`, `reports/06_Uncertainty_and_Model_Explainability.md`.

---

### 30. Uncertainty Estimation (Epistemic vs. Aleatoric)
- **Simple Definition:** Quantifying how confident a model is in its own predictions. Epistemic uncertainty stems from lack of training data; aleatoric uncertainty stems from inherent physical randomness and measurement noise.
- **Why It Matters:** Critical for decision-making. Knowing a prediction is $250 \pm 10$ allows confident policy action; knowing it is $250 \pm 95$ warrants caution.
- **How We Used It:** Estimated spatial uncertainty via tree ensemble standard deviation and temporal uncertainty via Monte Carlo Dropout.
- **Concrete Example:** High uncertainty in the Himalayan mountains (few sensors) vs. low uncertainty in Delhi (dense sensors).
- **Where It Appears:** `dashboard/app.py` (Module 6), `reports/06_Uncertainty_and_Model_Explainability.md`.

---

### 31. Ventilation Index (VI)
- **Simple Definition:** The product of Planetary Boundary Layer Height and horizontal Wind Speed:
  $$VI = PBLH \times WS \quad (\text{m}^2/\text{s})$$
- **Why It Matters:** Measures the volume rate at which the atmosphere flushes out surface pollutants. High VI means clean air; low VI means suffocating smog.
- **How We Used It:** Engineered as a key physical predictor in station and spatial models, and dynamically recomputed in the What-If Simulator.
- **Concrete Example:** If $PBLH = 200\text{ m}$ and $WS = 1.0\text{ m/s}$, $VI = 200\text{ m}^2/\text{s}$ (severe pollution trap). If $PBLH = 1500\text{ m}$ and $WS = 5.0\text{ m/s}$, $VI = 7500\text{ m}^2/\text{s}$ (pollutants dilute rapidly).
- **Where It Appears:** `src/features/feature_store.py`, `dashboard/app.py` (Module 5).

---

### 32. Planetary Boundary Layer Height (PBLH)
- **Simple Definition:** The thickness of the lowest layer of the atmosphere that directly interacts with Earth's surface and experiences turbulent mixing.
- **Why It Matters:** Acts as the "ceiling" of a room. When the ceiling drops, the same amount of smoke fills a smaller room, drastically increasing concentration.
- **How We Used It:** Extracted from ERA5 reanalysis; verified as one of the top 3 most important non-autoregressive features in our models.
- **Concrete Example:** On hot summer afternoons, the boundary layer expands to $2000\text{ meters}$. On cold winter nights in Delhi, it collapses to less than $200\text{ meters}$, trapping morning vehicle exhaust at street level.
- **Where It Appears:** `data/raw/existing_datasets/Meteorological_2024_2026_Long.parquet`, `reports/03_AQI_Feature_Engineering_and_Model_Training.md`.
"""

write_doc("reports/16_Project_Concepts_Explained_Simply.md", doc_16)

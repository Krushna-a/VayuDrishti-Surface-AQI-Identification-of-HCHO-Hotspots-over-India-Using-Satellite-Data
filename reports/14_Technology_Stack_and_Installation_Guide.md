# VayuDrishti: Technology Stack and Installation Guide

**Document Identifier:** `reports/14_Technology_Stack_and_Installation_Guide.md`  
**Master Document Reference:** [VayuDrishti_Final_Complete_Project_Documentation.md](file:///d:/Third%20Year/ML/Course%20Project/India_AQI_Prediction/reports/VayuDrishti_Final_Complete_Project_Documentation.md)  

---

## 1. System Requirements

- **Operating System:** Windows 10/11, Ubuntu 20.04+, or macOS (Apple Silicon / Intel).
- **Python Version:** Python 3.11 to 3.13 (tested and verified on Python 3.13.3).
- **RAM:** Minimum 8 GB (16 GB recommended for spatial grid visualization).
- **Storage:** Approximately 1.5 GB free disk space for repository, models, and processed Parquet data.

---

## 2. Core Dependencies and Architecture

| Library / Tool | Verified Version | Role in VayuDrishti |
| :--- | :--- | :--- |
| **Python** | 3.13.3 | Core programming language runtime |
| **Scikit-Learn** | 1.6.1 | Gradient boosting algorithms, KD-Tree, scalers, imputers |
| **XGBoost** | 3.1.1 | Comparative tree boosting baseline |
| **DuckDB** | 1.2.0 | Ultra-fast in-process OLAP SQL queries on Parquet files |
| **PyArrow** | 19.0.0 | High-performance Apache Parquet columnar storage engine |
| **Pandas / NumPy** | 2.2+ / 2.1+ | Array processing and tabular feature manipulations |
| **Streamlit** | 1.42+ | Web presentation framework and caching layer |
| **PyDeck** | 0.9.1 | Deck.gl WebGL-accelerated 3D geospatial map rendering |
| **Plotly** | 6.0.0 | Interactive time series, radar, and gauge charts |
| **Pytest** | 9.0.1 | Automated unit and integration testing suite (36 tests) |

---

## 3. Step-by-Step Installation

### Step 1: Clone the Repository
```bash
git clone https://github.com/your-username/India_AQI_Prediction.git
cd India_AQI_Prediction
```

### Step 2: Create and Activate Virtual Environment
```bash
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Required Dependencies
```bash
pip install -r requirements.txt
```

*(If requirements.txt is absent, install core packages directly:)*
```bash
pip install streamlit scikit-learn xgboost duckdb pyarrow pandas numpy pydeck plotly pytest
```

### Step 4: Run Automated Verification Tests
Confirm system integrity by executing the complete Pytest suite:
```bash
python -m pytest -v tests/
```
*Expected result: 36 passed in ~3 seconds.*

### Step 5: Launch the Web Dashboard
```bash
python -m streamlit run dashboard/app.py
```
Open `http://localhost:8501` in any modern web browser (Chrome, Firefox, Edge).

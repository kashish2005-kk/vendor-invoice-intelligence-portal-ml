# Invoice Intelligence ML System

An end-to-end machine learning system for automated **vendor invoice auditing** and **freight cost forecasting**, built with Python, SQLite, and scikit-learn.

This project streamlines accounts payable workflows by tackling two core operational problems:
1. **Freight Cost Prediction (Regression):** Estimating expected shipping/freight charges from invoice totals to spot overcharges or budgeting anomalies early.
2. **Invoice Risk Flagging (Binary Classification):** Automatically flagging potentially risky or mismatched invoices by comparing invoice-level records against aggregated purchase-order (`purchases`) receiving data.

---

## Project Architecture & Folder Structure

```text
INVOICE INTELLIGENCE ML SYSTEM/
├── Data/
│   └── inventory.db                       # SQLite database (vendor_invoice & purchases tables)
├── Freight Cost Prediction/
│   ├── models/
│   │   └── predict_freight_model.pkl      # Saved best regression model
│   ├── Data_Preprocessing.py              # Loads vendor_invoice, selects features, train/test split
│   ├── Model_Evaluation.py                # Computes MAE, RMSE, and R² metrics
│   ├── Model_Fitting.py                   # Trains Linear Regression, Decision Tree, Random Forest
│   └── Train Model.py                     # Orchestrates training, comparison, and model saving
├── Invoice Flagging/
│   ├── models/
│   │   ├── predict_flag_invoice.pkl       # Saved best RandomForestClassifier
│   │   └── scaler.pkl                     # Fitted StandardScaler artifact
│   ├── Data_PreProcessing.py              # SQL CTE join, rule-based labeling, split, scaling
│   ├── Model_Evaluation.py                # Accuracy and classification report evaluation
│   ├── Model_Fitting.py                   # 5-fold GridSearchCV over RandomForestClassifier (F1)
│   └── Train.py                           # Orchestrates training, evaluation, and artifact saving
├── Inference/
│   ├── predict_freight.py                 # Inference wrapper for freight cost prediction
│   └── predict_invoice_flag.py            # Inference wrapper for invoice risk flagging
├── Notebooks/
│   ├── Invoice Flagging.ipynb             # Exploration & prototyping for classification
│   └── Predicting Freight Cost.ipynb      # Exploration & prototyping for regression
├── app.py                                 # Application entry point consuming Inference wrappers
└── requirements.txt                       # Python dependencies
```

---

## How Machine Learning Is Used

### 1. Freight Cost Prediction (Regression Pipeline)
- **Data Source:** Queries the `vendor_invoice` table from `Data/inventory.db`.
- **Features & Target:** Uses invoice `Dollars` as the input feature (`X`) to predict `Freight` (`y`), split 80/20 (`random_state=42`).
- **Models Compared:**
  - `LinearRegression`
  - `DecisionTreeRegressor` (`max_depth=5`)
  - `RandomForestRegressor` (`max_depth=6`)
- **Evaluation & Selection:** Each model is evaluated using **MAE**, **RMSE**, and **$R^2$**. The model with the **lowest Mean Absolute Error (MAE)** is selected and serialized to `Freight Cost Prediction/models/predict_freight_model.pkl`.

### 2. Invoice Risk Flagging (Binary Classification Pipeline)
- **Data Engineering:** Joins `vendor_invoice` with a `PONumber`-level aggregation CTE of the `purchases` table to compute receiving delays, total brands, item quantities, and item-level dollar totals.
- **Target Labeling (`flag_invoice`):** Labels an invoice as high risk (`1`) if either condition holds (otherwise `0`):
  - The absolute mismatch between `invoice_dollars` and `total_item_dollars` exceeds `$5`.
  - The average receiving delay (`avg_receiving_delay`) exceeds `10` days.
- **Model Features:**
  - `invoice_quantity`
  - `invoice_dollars`
  - `Freight`
  - `total_item_quantity`
  - `total_item_dollars`
- **Preprocessing & Tuning:**
  - Splits data 80/20 (`random_state=42`) and applies `StandardScaler` (saved to `Invoice Flagging/models/scaler.pkl`).
  - Tunes a `RandomForestClassifier` via **5-fold `GridSearchCV`** across `n_estimators`, `max_depth`, `min_samples_split`, `min_samples_leaf`, and `criterion`, optimizing the **F1-score**.
- **Artifact:** Saves the best estimator to `Invoice Flagging/models/predict_flag_invoice.pkl`.

### 3. Inference Layer (`Inference/`)
Both scripts accept either a Python `dict` or a `pandas.DataFrame` and return an enriched `DataFrame` ready for downstream use in `app.py`:
- **`predict_freight.py`**: Loads `predict_freight_model.pkl`, aligns input columns to `model.feature_names_in_` when available, and appends `Predicted_Freight` (rounded).
- **`predict_invoice_flag.py`**: Loads both `predict_flag_invoice.pkl` and `scaler.pkl`, scales the 5 required features in the exact training order, and appends `Predicted_Flag`.

---

## Getting Started

### Prerequisites
- Python 3.9+
- Dependencies listed in `requirements.txt` (including `pandas`, `scikit-learn`, `joblib`, etc.)

### Installation
```bash
git clone <your-repo-url>
cd "Invoice Intelligence ML System"
python -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Training the Models
Run the training script inside each module directory (after ensuring `db_path` points to your local `Data/inventory.db`):

```bash
# 1. Freight Cost Prediction
cd "Freight Cost Prediction"
python "Train Model.py"

# 2. Invoice Flagging
cd "../Invoice Flagging"
python Train.py
```

### Running Inference
Test the standalone inference modules directly from the project root:

```bash
python Inference/predict_freight.py
python Inference/predict_invoice_flag.py
```

Or launch the main application:
```bash
python app.py
```

---

## Tech Stack
- **Language:** Python
- **Data Storage & Querying:** SQLite (`sqlite3`), SQL CTEs, `pandas`
- **Machine Learning:** `scikit-learn` (`LinearRegression`, `DecisionTreeRegressor`, `RandomForestRegressor`, `RandomForestClassifier`, `StandardScaler`, `GridSearchCV`)
- **Model Persistence:** `joblib`
- **Experimentation:** Jupyter Notebooks

---

## Potential Improvements
- Replace hardcoded Windows SQLite paths with relative `pathlib.Path` references (or environment variables).
- Align the `"Random Forest"` / `"Random Forest Regression"` lookup key in `Freight Cost Prediction/Train Model.py` to prevent a `KeyError` if Random Forest achieves the lowest MAE.
- Add stratified splitting (`stratify=y`), explicit `NaN` handling, and probability outputs (`predict_proba`) to the invoice flagging pipeline.
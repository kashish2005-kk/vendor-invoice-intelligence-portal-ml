from pathlib import Path
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = BASE_DIR / "Invoice Flagging" / "models" / "predict_flag_invoice.pkl"
DEFAULT_SCALER_PATH = BASE_DIR / "Invoice Flagging" / "models" / "scaler.pkl"

features = [
    "invoice_quantity",
    "invoice_dollars",
    "Freight",
    "total_item_quantity",
    "total_item_dollars",
]


def load_model(model_path: str | Path = DEFAULT_MODEL_PATH):
    """
    Load trained classifier.
    """
    return joblib.load(Path(model_path))


def load_scaler(scaler_path: str | Path = DEFAULT_SCALER_PATH):
    """
    Load fitted feature scaler.
    """
    return joblib.load(Path(scaler_path))


def predict_invoice_flag(input_data):
    """
    Predict flag for new vendor invoices.
    Parameters: input_data : dict or pd.DataFrame
    Returns: pd.DataFrame with predicted flag
    """
    model = load_model()
    scaler = load_scaler()

    input_df = (
        input_data.copy()
        if isinstance(input_data, pd.DataFrame)
        else pd.DataFrame(input_data)
    )

    # Scale the 5 features in the exact order used during training
    scaled_features = scaler.transform(input_df[features])

    # Match the column name expected by app.py
    input_df["Predicted_Flag"] = model.predict(scaled_features)
    return input_df


if __name__ == "__main__":
    sample_data = {
        "invoice_quantity": [1200, 600, 200, 1500],
        "invoice_dollars": [18500.0, 9000.0, 3000.0, 25000.0],
        "Freight": [450.5, 180.0, 60.0, 1450.0],
        "total_item_quantity": [1200, 480, 200, 1200],
        "total_item_dollars": [18500.0, 7200.0, 3000.0, 19500.0],
    }

    prediction = predict_invoice_flag(sample_data)
    print(prediction)
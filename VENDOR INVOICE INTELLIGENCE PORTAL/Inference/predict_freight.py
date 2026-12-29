from pathlib import Path
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = BASE_DIR / "Freight Cost Prediction" / "models" / "predict_freight_model.pkl"


def load_model(model_path: str | Path = DEFAULT_MODEL_PATH):
    """
    Load trained freight cost prediction model.
    """
    return joblib.load(Path(model_path))


def predict_freight_cost(input_data):
    """
    Predict freight cost for new vendor invoices.
    Parameters: input_data : dict or pd.DataFrame
    Returns: pd.DataFrame with predicted freight cost
    """
    model = load_model()

    if isinstance(input_data, pd.DataFrame):
        input_df = input_data.copy()
    else:
        input_df = pd.DataFrame(input_data)

    # Align features to what the fitted model expects (if available)
    expected_cols = getattr(model, "feature_names_in_", None)
    if expected_cols is not None:
        features_df = input_df.reindex(columns=expected_cols)
    else:
        features_df = input_df

    input_df["Predicted_Freight"] = model.predict(features_df).round()
    return input_df


if __name__ == "__main__":
    sample_data = {
        "Quantity": [1200, 600, 200, 150],
        "Dollars": [18500, 9000, 3000, 2000],
    }
    prediction = predict_freight_cost(sample_data)
    print(prediction)
# final pipeline to call all the helper fxns

import joblib
from pathlib import Path

from Data_Preprocessing import load_vendor_invoice_data, prepare_features, split_data
from Model_Fitting import (
    train_linear_regression,
    train_decision_tree,
    train_random_forest
)
from Model_Evaluation import eval_model

# main fxn 
def main():
    db_path = r"C:\Users\DELL\Desktop\Invoice Intelligence ML System\Data\inventory.db"
    model_dir = Path("models")
    model_dir.mkdir(exist_ok = True)

    # LOAD DATA
    df = load_vendor_invoice_data(db_path)

    # PREPARE DATA
    X, y = prepare_features(df)
    X_train, X_test, y_train, y_test = split_data(X,y)

    # TRAIN MODELS
    lr_model = train_linear_regression(X_train, y_train)
    dt_model = train_decision_tree(X_train, y_train)
    rf_model = train_random_forest(X_train, y_train)

    # EVALUATE MODELS
    results = []
    results.append(eval_model(lr_model, X_test, y_test, "Linear Regression"))
    results.append(eval_model(dt_model, X_test, y_test, "Decision Tree Regression"))
    results.append(eval_model(rf_model, X_test, y_test, "Random Forest Regression"))

    # SELECT BEST MODEL WITH LOWEST MAE
    best_model_info = min(results, key = lambda x: x["mae"])
    best_model_name = best_model_info["model_name"]

    best_model = {
        "Linear Regression": lr_model,
        "Decision Tree Regression": dt_model,
        "Random Forest": rf_model
    }[best_model_name]

    # SAVE THE BEST MODEL
    model_path = model_dir/"predict_freight_model.pkl"
    joblib.dump(best_model, model_path)

    print('--' * 30)

    print(f'\nThe Best Model Saved is: {best_model_name}')
    print(f'Model path: {model_path}')

    print('--'*30)


if __name__ == "__main__":
    main()

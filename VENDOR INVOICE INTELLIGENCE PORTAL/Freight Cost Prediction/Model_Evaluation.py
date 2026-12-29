# Pipeline for model evaluation 
# performance metrics 
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score


def eval_model(model, X_test, y_test, model_name):
    """
    Evaluate regression mdoel and return metrics.
    """
    predictions = model.predict(X_test)

    # mean absolute error (actual, predicted)
    mae = mean_absolute_error(y_test, predictions)

    # root mean squared error
    rmse = root_mean_squared_error(y_test, predictions)

    # r2 score 
    r2 = r2_score(y_test, predictions) * 100


    print(f'\n{model_name} Performance: ')
    print(f'MAE: {mae:.2f}')
    print(f'RMSE: {rmse:.2f}')
    print(f'R²: {r2:.2f}%')

    return {
        "model_name": model_name,
        "mae": mae,
        "rmse": rmse,
        "R² ": r2
    }
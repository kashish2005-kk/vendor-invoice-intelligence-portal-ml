from sklearn.metrics import confusion_matrix, make_scorer, f1_score, accuracy_score, classification_report

def evaluate_classifier(model, X_test, y_test, model_name):
    preds = model.predict(X_test)

    accuracy = accuracy_score(y_test, preds)
    report = classification_report(y_test, preds)

    print(f'\n{model_name} Performance')
    print(f'Accuracy: {accuracy:.2f}')
    print(report)
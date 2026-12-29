from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import make_scorer, f1_score


#train rrandom forest classifier
def train_random_forest(X_train_scaled, y_train):
    rfc = RandomForestClassifier(random_state=42, n_jobs = -1)
    #hyperparamenter tuning
    param_grid = {
    "n_estimators":[100,200,300],
    "max_depth":[None, 4, 5, 6],
    "min_samples_split": [2,3,5],
    "min_samples_leaf": [1,2,5],
    "criterion": ['gini', 'entropy']
    }
    scorer = make_scorer(f1_score)
    grid_search = GridSearchCV(
    estimator = rfc,
    param_grid = param_grid,
    scoring = scorer,
    cv = 5,
    verbose = 0,
    n_jobs = -1
    )

    grid_search.fit(X_train_scaled, y_train)
    return grid_search
    
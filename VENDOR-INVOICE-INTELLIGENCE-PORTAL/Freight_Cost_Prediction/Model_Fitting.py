# Pipeline for model fitting 
# importing multiple models to compare with one another and use occams razor to selcet the best one 
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor




# helper fxn to train train models
def train_linear_regression(X_train, y_train):
    model = LinearRegression()
    model.fit(X_train, y_train)
    return model

def train_decision_tree(X_train, y_train, max_depth = 5):
    model = DecisionTreeRegressor(max_depth= max_depth , random_state = 42)
    model.fit(X_train, y_train)
    return model

def train_random_forest(X_train, y_train, max_depth = 6):
    model = RandomForestRegressor(max_depth = max_depth , random_state = 42)
    model.fit(X_train, y_train)
    return model
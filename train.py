import pandas as pd

data = pd.read_csv("data/access_bank_loans.csv")

print(data.head())

print(data.shape)

print(data["high_risk"].value_counts())

features = ["age", "income", "loan_amount", "credit_score","employment_years", "num_dependants", "debt_ratio",]

x = data[features]
y = data["high_risk"]

print(x.shape)
print(x.head())

from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    x, y, test_size=0.2, random_state=42, stratify=y)

search = GridSearchCV(
    DecisionTreeClassifier(class_weight="balanced", random_state=42),
    param_grid={
        "max_depth": [2, 3, 4, 5],
        "min_samples_leaf": [5, 10, 20],
    },
    scoring="f1",
    cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42),
)
search.fit(X_train, y_train)

model = search.best_estimator_
predictions = model.predict(X_test)

print(search.best_params_)
print("Train:")
print(classification_report(y_train, model.predict(X_train), zero_division=0))
print("Test:")
print(classification_report(y_test, predictions, zero_division=0))
print("My model:")
print(confusion_matrix(y_test, predictions))

print("Always 0:")
print(confusion_matrix(y_test, [0] * len(y_test)))

import pickle
with open("model.pkl", "wb") as file:
    pickle.dump(model, file)
    print("Model saved")
 
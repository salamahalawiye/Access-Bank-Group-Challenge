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

from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    x, y, test_size=0.2, random_state=42, stratify=y)

print(X_train.shape, X_test.shape)
print(y_test.value_counts())

from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier(random_state=42)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

print(predictions)

from sklearn.metrics import classification_report, confusion_matrix

print("My model:")
print(confusion_matrix(y_test, predictions))

baseline = [0] * len(y_test)

print("Always 0:")
print(confusion_matrix(y_test, baseline))

import pickle

with open ("model.pkl", "wb") as file:
    pickle.dump(model, file)

    print("Model saved")

    
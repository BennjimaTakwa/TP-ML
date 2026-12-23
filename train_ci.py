import shutil

import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

MODEL_DIR = "model"

df = pd.read_csv("churn_data.csv")
X = pd.get_dummies(df.drop(columns="churn"), columns=["abonnement"], drop_first=True)
y = df["churn"]

model = RandomForestClassifier(n_estimators=100, random_state=42).fit(X, y)

shutil.rmtree(MODEL_DIR, ignore_errors=True)
mlflow.sklearn.save_model(model, MODEL_DIR, serialization_format="cloudpickle")
print(f"Model trained and written to the {MODEL_DIR}/ folder")

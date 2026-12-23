import os

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient
from sklearn.ensemble import RandomForestClassifier

MODEL_NAME = "churn-model"

mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
mlflow.set_experiment("churn-docker")

df = pd.read_csv("churn_data.csv")
X = pd.get_dummies(df.drop(columns="churn"), columns=["abonnement"], drop_first=True)
y = df["churn"]

model = RandomForestClassifier(n_estimators=100, random_state=42).fit(X, y)

with mlflow.start_run(run_name="compose-seed"):
    info = mlflow.sklearn.log_model(
        model,
        name="model",
        registered_model_name=MODEL_NAME,
        serialization_format="cloudpickle",
    )

version = info.registered_model_version
MlflowClient().set_registered_model_alias(MODEL_NAME, "champion", version)
print(f"Version {version} of {MODEL_NAME} registered with the champion alias")

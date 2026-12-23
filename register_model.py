import mlflow
from mlflow import MlflowClient

MODEL_NAME = "churn-model"

mlflow.set_tracking_uri("sqlite:///mlflow.db")

runs = mlflow.search_runs(
    experiment_names=["churn-prediction"],
    filter_string="attributes.status = 'FINISHED'",
    order_by=["metrics.f1 DESC"],
)
best = runs.iloc[0]
print(f"Best run: {best['tags.mlflow.runName']} | id: {best['run_id'][:8]}...")

version = mlflow.register_model(f"runs:/{best['run_id']}/model", MODEL_NAME).version
print(f"Model registered: {MODEL_NAME} | version {version}")

MlflowClient().set_registered_model_alias(MODEL_NAME, "champion", version)
print(f"Alias 'champion' -> version {version}")

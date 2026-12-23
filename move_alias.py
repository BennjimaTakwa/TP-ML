import mlflow
from mlflow import MlflowClient

MODEL_NAME = "churn-model"
ALIAS = "champion"

mlflow.set_tracking_uri("sqlite:///mlflow.db")
client = MlflowClient()


def champion_version():
    return client.get_model_version_by_alias(MODEL_NAME, ALIAS).version


runs = mlflow.search_runs(
    experiment_names=["churn-prediction"],
    filter_string="tags.mlflow.runName = 'trial-2' AND attributes.status = 'FINISHED'",
)
challenger = mlflow.register_model(f"runs:/{runs.iloc[0]['run_id']}/model", MODEL_NAME).version
print("New version created:", challenger)

current = champion_version()
print("Current champion: version", current)

client.set_registered_model_alias(MODEL_NAME, ALIAS, challenger)
print("After the move: champion -> version", champion_version())

client.set_registered_model_alias(MODEL_NAME, ALIAS, current)
print("After going back: champion -> version", champion_version())

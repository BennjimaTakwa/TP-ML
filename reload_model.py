import mlflow
import mlflow.sklearn
import pandas as pd

runs = mlflow.search_runs(
    experiment_names=["churn-prediction"],
    filter_string="attributes.status = 'FINISHED'",
    order_by=["metrics.f1 DESC"],
)
run_id = runs.iloc[0]["run_id"]

model = mlflow.sklearn.load_model(f"runs:/{run_id}/model")
print("Model reloaded:", type(model).__name__)
print("Number of expected variables:", model.n_features_in_)

customer = pd.DataFrame(
    [
        {
            "age": 35,
            "salaire": 2500,
            "anciennete": 1,
            "consommation": 10,
            "abonnement_Premium": False,
            "abonnement_Standard": True,
        }
    ]
)[list(model.feature_names_in_)]

print("Will the customer leave? ->", "YES" if model.predict(customer)[0] == 1 else "NO")

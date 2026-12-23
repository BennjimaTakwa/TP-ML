import mlflow

COLUMNS = [
    "tags.mlflow.runName",
    "params.n_estimators",
    "params.max_depth",
    "metrics.accuracy",
    "metrics.f1",
]

runs = mlflow.search_runs(
    experiment_names=["churn-prediction"],
    filter_string="attributes.status = 'FINISHED'",
    order_by=["metrics.f1 DESC"],
)
print(runs[COLUMNS].to_string(index=False))

best = runs.iloc[0]
print(f"\nBest run: {best['tags.mlflow.runName']} | id: {best['run_id'][:8]}...")

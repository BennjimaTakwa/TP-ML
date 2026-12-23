import mlflow
import mlflow.sklearn
import pandas as pd

mlflow.set_tracking_uri("sqlite:///mlflow.db")

model = mlflow.sklearn.load_model("models:/churn-model@champion")
print("Model loaded:", type(model).__name__)
print("Expected variables:", list(model.feature_names_in_))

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

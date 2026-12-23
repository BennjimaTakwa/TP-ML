import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

EXPERIMENT = "churn-prediction"
ALL_FEATURES = ["age", "salaire", "abonnement", "anciennete", "consommation"]


def split(df, features):
    X = pd.get_dummies(df[features], drop_first=True)
    return train_test_split(X, df["churn"], test_size=0.2, random_state=42)


def run_trial(df, name, n_estimators, max_depth, features):
    X_train, X_test, y_train, y_test = split(df, features)

    with mlflow.start_run(run_name=name):
        model = RandomForestClassifier(
            n_estimators=n_estimators, max_depth=max_depth, random_state=42
        )
        model.fit(X_train, y_train)
        pred = model.predict(X_test)

        metrics = {
            "accuracy": accuracy_score(y_test, pred),
            "precision": precision_score(y_test, pred, zero_division=0),
            "recall": recall_score(y_test, pred, zero_division=0),
            "f1": f1_score(y_test, pred, zero_division=0),
        }
        mlflow.log_params(
            {
                "n_estimators": n_estimators,
                "max_depth": max_depth,
                "features": ",".join(features),
            }
        )
        mlflow.log_metrics(metrics)
        mlflow.sklearn.log_model(model, name="model", serialization_format="cloudpickle")

    print(f"{name} -> accuracy: {metrics['accuracy']:.3f} | f1: {metrics['f1']:.3f}")


if __name__ == "__main__":
    data = pd.read_csv("churn_data.csv")
    mlflow.set_experiment(EXPERIMENT)

    run_trial(data, "trial-1", 100, 5, ALL_FEATURES)
    run_trial(data, "trial-2", 50, 3, ALL_FEATURES)
    run_trial(data, "trial-3", 100, 5, [f for f in ALL_FEATURES if f != "salaire"])

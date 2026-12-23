import shutil

import mlflow
import mlflow.sklearn

MODEL_DIR = "model"

mlflow.set_tracking_uri("sqlite:///mlflow.db")
model = mlflow.sklearn.load_model("models:/churn-model@champion")

shutil.rmtree(MODEL_DIR, ignore_errors=True)
mlflow.sklearn.save_model(model, MODEL_DIR, serialization_format="cloudpickle")
print(f"Champion exported to the {MODEL_DIR}/ folder")

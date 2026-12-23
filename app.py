from typing import Literal

import mlflow
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

mlflow.set_tracking_uri("sqlite:///mlflow.db")
model = mlflow.sklearn.load_model("models:/churn-model@champion")

app = FastAPI(title="Churn API")


class Customer(BaseModel):
    age: int
    salaire: float
    abonnement: Literal["Basique", "Standard", "Premium"]
    anciennete: float
    consommation: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(customer: Customer):
    row = pd.get_dummies(pd.DataFrame([customer.model_dump()]))
    row = row.reindex(columns=model.feature_names_in_, fill_value=0)
    churn = int(model.predict(row)[0])
    return {
        "churn": churn,
        "message": "The customer will leave" if churn else "The customer stays",
    }

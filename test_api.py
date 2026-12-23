import requests

URL = "http://localhost:8000"

AT_RISK = {"age": 35, "salaire": 2500, "abonnement": "Standard", "anciennete": 1, "consommation": 10}
LOYAL = {"age": 50, "salaire": 4000, "abonnement": "Premium", "anciennete": 10, "consommation": 80}

print("GET /health ->", requests.get(f"{URL}/health").json())

for label, customer in [("customer 1", AT_RISK), ("customer 2", LOYAL)]:
    r = requests.post(f"{URL}/predict", json=customer)
    print(f"POST /predict ({label}) ->", r.status_code, r.json())

r = requests.post(f"{URL}/predict", json={**AT_RISK, "age": "abc"})
print("POST /predict (age='abc') ->", r.status_code)
print("Message:", r.json()["detail"][0]["msg"])

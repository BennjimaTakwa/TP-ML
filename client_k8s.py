import sys

import requests

if len(sys.argv) != 2:
    sys.exit("usage: python client_k8s.py <api-url>")

url = sys.argv[1].rstrip("/")
customer = {"age": 35, "salaire": 2500, "abonnement": "Standard", "anciennete": 1, "consommation": 10}

for i in range(1, 21):
    r = requests.post(f"{url}/predict", json=customer)
    print(i, r.status_code, r.json())

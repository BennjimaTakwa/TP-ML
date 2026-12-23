# Reflection

## Lab 3 — Experiment tracking with MLflow

**1. Which model is the best? Can you prove it?**
Yes. Every trial is recorded as an MLflow run with its parameters and metrics. Sorting the runs by f1 (in the UI or with `read_runs.py`) shows that trial-1 and trial-3 are tied (accuracy 0.99, f1 0.889), while trial-2 is clearly weaker (f1 0.333) even though its accuracy (0.96) looks good. With equal results we keep trial-3, the simpler model that does not use the salary column. The proof is dated and kept in MLflow.

**2. Can you give back exactly the model of Trial 1?**
Yes. Each run keeps its own model as an artifact, so nothing is overwritten. `mlflow.sklearn.load_model("runs:/<run_id>/model")` reloads the exact model of a given run without retraining (see `reload_model.py`).

**3. Can a classmate reproduce your work on another machine?**
Partly. The code is on GitHub, and each run records its parameters and the library versions (`requirements.txt`, `python_env.yaml`). But `mlruns/` and `mlflow.db` stay on my machine, so a classmate has to rerun the scripts to get their own runs, and getting an identical environment is still not guaranteed. Docker (Labs 5–6) will solve that.

## Lab 4 — Model Registry and FastAPI

**1. How do we officially designate the model to use?**
With the `champion` alias in the MLflow Model Registry. `models:/churn-model@champion` always points to the chosen version, so nobody has to remember a run id. Moving the alias to another version takes one line (`move_alias.py`).

**2. How can an application use the model?**
Through the API (`app.py`). Any application sends a `POST /predict` request with the customer as JSON, and the response contains the prediction (`churn` 0 or 1 plus a message). The application never loads the model itself, and invalid inputs are rejected with a 422 error.

**3. What happens when we change champion?**
We move the alias to the new version and restart the API, which loads the champion at startup. Neither the API code nor the client applications change, because they only refer to `@champion` and `/predict`.

## Lab 5 — Docker and Docker Compose

**1. What is the difference between an image and a container?**
The image is a read-only template: base system, Python, libraries, `app.py` and the model. A container is a running instance of that image. Several containers can start from the same image, and deleting a container leaves the image untouched.

**2. Why install the libraries before copying `app.py`?**
Each Dockerfile instruction is a cached layer. Libraries rarely change while the code changes all the time, so installing them first means a code change only rebuilds the last layers. A rebuild goes from minutes to a couple of seconds.

**3. What happens without `-p` in `docker run`?**
The API runs inside the container but no port of my machine is linked to it, so `localhost:8000` refuses the connection even though `docker logs` shows a healthy server.

**4. Why `http://mlflow:5000` and not `localhost:5000` under Compose?**
Inside a container, `localhost` is the container itself. Compose creates a private network where every service is reachable by its name, so the API reaches the server through `mlflow`. MLflow has to accept that host name, which is why `--allowed-hosts` is set.

**5. `docker compose down` vs `docker compose down -v`?**
`down` removes the containers and the network but keeps the volumes, so the runs and the registered champion are still there at the next `up`. `down -v` also deletes `mlflow-data`, and the model has to be registered again.

**6. Why is the Dockerfile in Git but not the model?**
The Dockerfile is a few lines of source that diff well. The model is a generated binary that `export_model.py` can rebuild at any time and that is already versioned by the MLflow registry.

**7. Why work on `tp5-docker-compose` instead of `develop`?**
`develop` must always work. The lab branch holds the trial and error, and it is merged only once the lab is validated, which also keeps one readable branch per lab.

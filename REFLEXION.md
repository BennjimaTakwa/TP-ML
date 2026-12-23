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

## Lab 6 — CI/CD with GitHub Actions and Jenkins

**1. What is the difference between CI and CD?**
CI checks every change automatically: install, train, test, build. CD goes one step further and produces the deliverable on its own, here the `churn-api` image published to GHCR. CI answers "does it work?", CD answers "what do we ship?".

**2. Why does the pipeline train the model instead of fetching it from Git?**
`model/` is ignored by Git and a runner only receives what is in the repository. Retraining with `random_state=42` gives the same model on every run and proves the project rebuilds from scratch.

**3. What is `needs: tests` for?**
It orders the jobs: `image` starts only when `tests` is green, so a failing test never produces an image.

**4. Why publish only from `develop`?**
`develop` holds validated work. Lab branches still test and build the image, but publishing from them would fill the registry with throwaway images and could overwrite `latest` with unfinished code.

**5. Why can't GitHub call `http://localhost:8080`, and what does ngrok do?**
For GitHub, `localhost` is GitHub's own machine, and my PC has no public address. ngrok opens an outgoing tunnel and hands out a public HTTPS URL that forwards to port 8080.

**6. What is a webhook, and why is it better than polling?**
An HTTP POST that GitHub sends to a URL when an event happens, here a push. Jenkins reacts within seconds instead of checking every few minutes, and nothing runs when nothing changed.

**7. Why is the GitHub token stored in Jenkins Credentials?**
The Jenkinsfile is versioned and the repository is public: a token written in it would be readable by anyone and would stay in the history. Credentials keeps it encrypted, injects it only in the stage that needs it and masks it in the logs.

**8. Why mount the Docker socket in the Jenkins container, and what is the risk?**
The container only ships the Docker client; the socket lets it drive the engine of my machine to build images. The flip side is that any pipeline gets full control of Docker on the host, which is only acceptable on a personal machine running my own repository.

**9. Two differences between GitHub Actions and Jenkins?**
Actions runs on runners provided by GitHub with nothing to install, while Jenkins is a server I host and maintain. Actions triggers natively on a push, while Jenkins needs a reachable URL for the webhook (ngrok here). The pipelines are also written differently: YAML for Actions, a Groovy `Jenkinsfile` for Jenkins.

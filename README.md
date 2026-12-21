# Student Registration DevOps Final Project

This is the final-term version of the student registration application used in the midterm. The visible pages and Selenium checks are preserved, but the application is now split into three deployable parts:

- `frontend`: Flask web pages, login session, and form handling
- `backend`: Flask JSON API, validation, and database access
- `database`: PostgreSQL with the initial table script

Docker Compose runs all three services on one private Docker network. Kubernetes runs the same three images as separate deployments and services. PostgreSQL data is stored outside the database container in a named Docker volume or a Kubernetes persistent volume claim.

## Project structure

```text
frontend/                 Frontend source and Dockerfile
backend/                  Backend API source and Dockerfile
database/                 PostgreSQL image and init.sql
tests/                    Selenium pytest test files
pages/                    Selenium Page Object Model classes
test_data/                CSV test data
kubernetes/               Kubernetes objects for all three parts
.github/workflows/         GitHub Actions CI/CD pipeline
compose.yaml              Three-service Docker Compose file
```

## Demo login

- Username: `admin`
- Password: `Admin123!`

Registered students are data records. They do not become login accounts.

## Run with Docker Compose

Docker Desktop must be running. In PowerShell, open this project folder and create the local environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the two placeholder secrets. Then build and start the application:

```powershell
docker compose up -d --build --wait
docker compose ps
```

Open <http://localhost:5000>. To see logs or stop the project:

```powershell
docker compose logs -f
docker compose down
```

`docker compose down` keeps the named database volume. Do not add `-v` unless the saved database data should also be deleted.

## Check the three-service connection

```powershell
docker compose exec frontend python -c "import urllib.request; print(urllib.request.urlopen('http://backend:5001/health').read().decode())"
docker compose exec backend python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:5001/health').read().decode())"
docker compose exec database psql -U student_app -d student_registration -c "SELECT id, full_name, email, student_id, department FROM students ORDER BY id;"
```

The frontend uses the service name `backend`. The backend uses the service name `database`. These names work because all three services share `student-registration-network`.

## Run the Selenium suite

Create a Python environment and install the test packages:

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
$env:SELENIUM_BASE_URL = "http://localhost:5000"
$env:SELENIUM_BROWSER = "chrome"
pytest -v --html=reports\selenium-report.html --self-contained-html
```

If Compose is not running, the test fixture starts temporary local frontend and backend processes with an isolated SQLite database. In CI, Compose is started first, so Selenium checks the complete three-container application.

## Run on Kubernetes in Docker Desktop

Enable Kubernetes in Docker Desktop settings and wait until it reports that the cluster is running. Build the images first, then deploy:

```powershell
docker compose build
kubectl apply -f kubernetes\all-in-one.yaml
kubectl get pods -n student-registration
kubectl get services -n student-registration
kubectl get pvc -n student-registration
kubectl rollout status deployment/database -n student-registration
kubectl rollout status deployment/backend -n student-registration
kubectl rollout status deployment/frontend -n student-registration
```

On Docker Desktop, try <http://localhost> after the `frontend` LoadBalancer receives an external address. A reliable demo method is port forwarding:

```powershell
kubectl port-forward service/frontend 8080:80 -n student-registration
```

Keep that PowerShell window open and visit <http://localhost:8080>. Stop port forwarding with `Ctrl+C`.

To remove the Kubernetes objects:

```powershell
kubectl delete -f kubernetes\all-in-one.yaml
```

Deleting the namespace also deletes its persistent volume claim, so do that only when the Kubernetes database data is no longer needed.

## Docker Hub images

The Compose and Kubernetes files use these image names:

- `hamzainayat/student-registration-frontend:latest`
- `hamzainayat/student-registration-backend:latest`
- `hamzainayat/student-registration-database:latest`

For a manual push:

```powershell
docker login
docker compose build
docker compose push
```

## GitHub Actions setup

The workflow in `.github/workflows/ci-cd.yml` runs on pushes and pull requests to `main`. It builds the three images, starts Compose, executes Selenium, uploads the HTML report, creates a temporary Kubernetes cluster, and deploys all services. A push to `main` also publishes the images to Docker Hub.

Add these GitHub repository secrets before the first push to `main`:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN`

Use a Docker Hub access token, not the account password.

## Useful demonstration commands

```powershell
docker compose ps
docker image ls
docker volume ls
docker network inspect student-registration-network
kubectl get pods -n student-registration
kubectl get services -n student-registration
kubectl get deployments -n student-registration
kubectl get pvc -n student-registration
```

These commands show the three containers, three custom images, persistent database storage, shared network, running Kubernetes pods, services, and deployments.

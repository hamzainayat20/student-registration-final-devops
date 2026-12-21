# Final-Term DevOps Lab Short Report

**Student:** Hamza Inayat  
**Registration number:** SP 23-BSE-120

## Application

The project is a student registration website. A user signs in with the demo account, opens a registration form, and saves student details. The dashboard reads the saved records and displays them in a table.

## Three-part design

The application has separate frontend, backend, and database parts. The frontend serves the web pages and sends registration requests to the backend API. The backend validates each request and reads or writes PostgreSQL data. The database stores the student records. Each part has its own Dockerfile.

## Docker Compose

Docker Compose builds and runs the three containers together. They use one private bridge network, so the frontend can reach `backend` and the backend can reach `database` by service name. A named volume stores PostgreSQL files outside the database container. Recreating the database container therefore does not remove the records.

## CI/CD

GitHub Actions is used for CI/CD. A push or pull request to the `main` branch starts the workflow. It builds all images, starts the Compose application, runs the Selenium suite, stores the HTML test report, creates a temporary Kubernetes cluster, and deploys the application. On a push to `main`, it also publishes the three images to Docker Hub.

## Kubernetes

Kubernetes runs one database pod, two backend pods, and two frontend pods. ClusterIP services give the database and backend stable internal addresses. A LoadBalancer service exposes the frontend. A persistent volume claim stores PostgreSQL data. Readiness and liveness probes allow Kubernetes to check whether each part is working.

## Selenium tests

The Selenium tests cover successful and failed login, empty fields, navigation, logout, successful student registration, and registration validation. Pytest fixtures start the application when needed, open the browser, provide CSV test data, and close the browser after each test. The Page Object Model keeps page locators and page actions separate from test cases.

## Evidence to add after the live run

- Three Dockerfiles and the Compose YAML file
- Three running Compose containers
- Docker named volume and common network
- Successful GitHub Actions workflow
- Docker Hub repositories for all three images
- `kubectl get pods` output
- `kubectl get services` output
- Working application through the Kubernetes frontend service
- Successful Selenium HTML report

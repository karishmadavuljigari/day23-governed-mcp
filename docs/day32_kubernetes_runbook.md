\# Day 32 — Kubernetes Deployment Runbook



\## 1. Objective



Deploy the Day 23 Governed MCP application to a local Kubernetes cluster using Docker Desktop Kubernetes.



The deployment includes health probes, resource requests and limits, Kubernetes Secrets, a Service and rollout management.



\## 2. Architecture



The deployment flow is:



1\. Python application packaged into a Docker image.

2\. Docker Desktop Kubernetes runs the application inside a Pod.

3\. A Kubernetes Deployment manages the Pod.

4\. Readiness and liveness probes monitor the application process.

5\. A Kubernetes Service provides stable internal network access.

6\. Kubernetes Secrets provide runtime credentials and the Snowflake private key.



The MCP server listens on port 8002.



\## 3. Docker image



Image name: `governed-data-mcp:day32`



The Dockerfile:

\- Uses Python 3.12 slim as the base image.

\- Installs dependencies from `requirements.txt`.

\- Copies application code into `/app`.

\- Exposes port 8002.

\- Starts the application using `python -m app.main`.



Sensitive files such as `.env` and private keys are excluded through `.dockerignore`.



Build command:



`docker build -t governed-data-mcp:day32 .`



\## 4. Kubernetes resources



\### Deployment



Manifest: `k8s/deployment.yaml`



\- Deployment name: `governed-data-mcp`

\- Desired replicas: 1

\- Container port: 8002

\- Image: `governed-data-mcp:day32`

\- Service account token automounting disabled.



\### Health probes



Readiness probe:

\- Endpoint: `/health/ready`

\- Initial delay: 10 seconds

\- Period: 5 seconds



Liveness probe:

\- Endpoint: `/health/live`

\- Initial delay: 15 seconds

\- Period: 10 seconds



The readiness probe controls whether the Pod receives Service traffic. The liveness probe detects an unhealthy application process and can trigger a restart.



Note: These health endpoints currently verify application-process responsiveness, not live database connectivity.



\### Resource configuration



| Resource | Request | Limit |

|---|---:|---:|

| CPU | 100m | 500m |

| Memory | 256Mi | 768Mi |



Requests help Kubernetes schedule workloads. Limits constrain container resource consumption.



\### Secrets



Two Kubernetes Secrets are used:



\- `day23-mcp-secrets`: environment configuration from the local `.env` file.

\- `day23-mcp-key`: Snowflake private key file.



The private key is mounted read-only inside the container at `/run/secrets`.



Secrets were created imperatively using `kubectl create secret generic`. Actual secret values are intentionally not stored in Git.



Kubernetes Secret data is base64-encoded by default; base64 is not encryption.



\### Service



Manifest: `k8s/service.yaml`



\- Name: `governed-data-mcp`

\- Type: ClusterIP

\- Service port: 8002

\- Target port: 8002



\## 5. Deployment and verification



Validate manifests:



`kubectl apply --dry-run=client -f k8s/deployment.yaml`



`kubectl apply --dry-run=client -f k8s/service.yaml`



Apply resources:



`kubectl apply -f k8s/deployment.yaml`



`kubectl apply -f k8s/service.yaml`



Check resources:



`kubectl get pods`



`kubectl get deployments`



`kubectl get services`



Inspect configuration:



`kubectl describe deployment governed-data-mcp`



`kubectl describe pod -l app=governed-data-mcp`



Inspect logs:



`kubectl logs deployment/governed-data-mcp`



Check rollout:



`kubectl rollout status deployment/governed-data-mcp`



\## 6. Service access test



Start port forwarding:



`kubectl port-forward service/governed-data-mcp 8002:8002`



In another terminal, test readiness:



`curl.exe -i http://127.0.0.1:8002/health/ready`



Expected response:



HTTP 200 OK



`{"status":"ready"}`



Stop port forwarding with Ctrl+C after testing.



\## 7. Container inspection



Check application configuration without displaying credentials:



`kubectl exec deployment/governed-data-mcp -- python -c "import os; print('APP\_ENV:', os.getenv('APP\_ENV')); print('Snowflake key exists:', os.path.exists(os.getenv('SNOWFLAKE\_PRIVATE\_KEY\_PATH', '')))"`



The test confirmed that the environment configuration was injected and the private key file was mounted.



\## 8. Rollout and rollback practice



The image was tagged as `governed-data-mcp:day32-v2` for a rollout rehearsal.



Update image:



`kubectl set image deployment/governed-data-mcp governed-data-mcp=governed-data-mcp:day32-v2`



Check rollout:



`kubectl rollout status deployment/governed-data-mcp`



Roll back:



`kubectl rollout undo deployment/governed-data-mcp`



Verify the final image and rollout status:



`kubectl describe deployment governed-data-mcp`



Detailed evidence is recorded in `day32\_rollback\_proof.md`.



Limitation: Both image tags refer to the same underlying Docker image ID. This exercise demonstrates Kubernetes rollout and rollback mechanics, not a rollback between different application versions.



\## 9. Final observed status



\- Kubernetes node: Ready.

\- Deployment: 1 desired replica and 1 available replica.

\- Pod: Running and Ready.

\- Service: ClusterIP created and tested.

\- Health endpoints: HTTP 200 responses.

\- Runtime configuration: Verified.

\- Snowflake private key mount: Verified.

\- Rollout and rollback: Successfully rehearsed.



\## 10. Scope



The local Kubernetes deployment was completed using Docker Desktop Kubernetes.



Azure Container Apps deployment was not performed, following the panel's instruction.

# NetPulse Docker and Kubernetes Lab Documentation

## Overview

NetPulse is a local Docker and Kubernetes capstone workspace for a network operations dashboard. It contains four workloads:

| Component | Purpose | Container image | Port |
|---|---|---|---|
| PostgreSQL | Stores NetPulse data | `postgres:16-alpine` | `5432` |
| FastAPI backend | Provides health and inventory API endpoints | `netpulse-backend:v1` | `8000` |
| React frontend | Displays the network dashboard through Nginx | `netpulse-frontend:v1` | `80` |
| Poller | Simulates or performs periodic network polling | `netpulse-poller:v1` | None |

The dashboard uses demo inventory data unless the poller is configured with real network targets and SNMPv3 credentials.

## Repository Layout

```text
netpulse-k8s-lab/
├── backend/
│   ├── app/main.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .dockerignore
├── frontend/
│   ├── src/
│   ├── nginx.conf
│   ├── package.json
│   ├── Dockerfile
│   └── .dockerignore
├── poller/
│   ├── poller.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .dockerignore
├── k8s/
│   ├── 00-namespace.yaml
│   ├── 01-config-secret.yaml
│   ├── 02-postgres.yaml
│   ├── 03-backend.yaml
│   ├── 04-frontend.yaml
│   └── 05-poller.yaml
├── docker-compose.yml
└── README.md
```

## Prerequisites

Install and verify:

- Docker Engine and Docker Compose
- `kubectl`
- Minikube
- A Docker-compatible Linux, Windows WSL2, or macOS environment

```bash
docker --version
docker compose version
kubectl version --client
minikube version
```

## Docker Compose

Build the local images:

```bash
docker build -t netpulse-backend:v1 ./backend
docker build -t netpulse-frontend:v1 ./frontend
docker build -t netpulse-poller:v1 ./poller
```

Start the complete local stack:

```bash
docker compose up -d
docker compose ps
docker compose logs -f
```

Verify the services:

- Backend health: `http://localhost:8000/health`
- Dashboard: `http://localhost:8080`
- API through the frontend proxy: `http://localhost:8080/api/health`

Stop and remove the Compose stack:

```bash
docker compose down
```

The PostgreSQL volume is named `pgdata`. Add `-v` to remove it as well:

```bash
docker compose down -v
```

## Kubernetes Deployment

### 1. Start Minikube

```bash
minikube start --driver=docker --cpus=2 --memory=4096
kubectl get nodes
```

### 2. Load local images

The lab uses locally built images instead of pushing them to a registry:

```bash
minikube image load netpulse-backend:v1
minikube image load netpulse-frontend:v1
minikube image load netpulse-poller:v1
```

### 3. Deploy the resources

```bash
kubectl apply -f k8s/
```

Watch startup progress:

```bash
kubectl get pods -n netpulse -w
kubectl get all,pvc -n netpulse
```

All Pods should eventually report `Running` and `1/1 Ready`.

### 4. Open the dashboard

```bash
minikube service netpulse-frontend -n netpulse
```

Or use local port forwarding:

```bash
kubectl port-forward -n netpulse service/netpulse-frontend 18080:80
kubectl port-forward -n netpulse service/netpulse-backend 18000:8000
```

Then open:

- Dashboard: `http://127.0.0.1:18080`
- Backend health: `http://127.0.0.1:18000/health`

## Kubernetes Configuration

- `netpulse` contains all deployed resources.
- `netpulse-config` stores non-sensitive settings.
- `netpulse-secret` stores PostgreSQL credentials and the database URL.
- `postgres-pvc` requests 2 GiB of persistent PostgreSQL storage.
- The backend Deployment maintains two replicas and HTTP health probes.
- The frontend Deployment maintains two replicas and uses a NodePort on `30080`.
- The poller Deployment runs one worker replica.

## Common Operations

### Test Pod self-healing

```bash
kubectl get pods -n netpulse -l app=netpulse-backend
kubectl delete pod -n netpulse <backend-pod-name>
kubectl get pods -n netpulse -l app=netpulse-backend
```

### Scale the backend

```bash
kubectl scale deployment netpulse-backend -n netpulse --replicas=4
kubectl get pods -n netpulse -l app=netpulse-backend
kubectl scale deployment netpulse-backend -n netpulse --replicas=2
```

### Inspect logs

```bash
kubectl logs -n netpulse -l app=netpulse-backend --tail=30
kubectl logs -n netpulse -l app=netpulse-poller --tail=30
kubectl logs -n netpulse -l app=netpulse-postgres --tail=30
```

### Open a shell in the backend

```bash
kubectl exec -it -n netpulse deploy/netpulse-backend -- /bin/sh
```

### Perform a rolling update

```bash
docker build -t netpulse-backend:v2 ./backend
minikube image load netpulse-backend:v2
kubectl set image deployment/netpulse-backend backend=netpulse-backend:v2 -n netpulse
kubectl rollout status deployment/netpulse-backend -n netpulse
```

### Roll back

```bash
kubectl rollout undo deployment/netpulse-backend -n netpulse
kubectl rollout status deployment/netpulse-backend -n netpulse
```

## Troubleshooting

| Symptom | Likely cause | Check or fix |
|---|---|---|
| `ImagePullBackOff` or `ErrImageNeverPull` | Image is absent from Minikube | Run `minikube image load <image>:v1` |
| Backend `CrashLoopBackOff` | PostgreSQL is not ready or `DATABASE_URL` is wrong | Inspect `kubectl logs` and verify `netpulse-secret` |
| Docker permission denied | User is outside the Docker group | Run `sudo usermod -aG docker $USER`, log out, and back in |
| Frontend API returns `502` | Backend Service name or readiness is wrong | Verify `netpulse-backend:8000` and backend readiness |
| PostgreSQL remains `ContainerCreating` | PVC storage is not bound | Run `kubectl describe pod -n netpulse <postgres-pod>` |

Useful diagnostic commands:

```bash
kubectl describe pod -n netpulse <pod-name>
kubectl get events -n netpulse --sort-by=.lastTimestamp
kubectl get endpoints -n netpulse
```

## Device Data

The inventory currently displayed by the dashboard is seed/demo data. It does not represent discovered physical equipment. The three sample entries use:

- `edge-sw-01`: `192.168.10.11`
- `edge-rtr-01`: `192.168.10.1`
- `access-sw-02`: `192.168.10.22`

To poll real Cisco devices, provide reachable targets and SNMPv3 credentials through ConfigMaps or Secrets, implement the SNMP queries in `poller/poller.py`, and ensure the Pod has network access to those targets.

## Cleanup

Remove all Kubernetes resources:

```bash
kubectl delete namespace netpulse
```

Stop Minikube:

```bash
minikube stop
```

Optionally delete the local cluster:

```bash
minikube delete
```

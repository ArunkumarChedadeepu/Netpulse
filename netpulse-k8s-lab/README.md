# NetPulse Kubernetes Lab

A complete Docker and Kubernetes lab for the NetPulse network operations dashboard.

See [DOCUMENTATION.md](DOCUMENTATION.md) for the complete architecture, setup, operations, and troubleshooting guide.

## Project structure

- `backend/`: FastAPI API
- `frontend/`: React and Nginx dashboard
- `poller/`: Cisco polling worker
- `docker-compose.yml`: Local container stack
- `k8s/`: Kubernetes resources

## Docker Compose

```bash
docker build -t netpulse-backend:v1 ./backend
docker build -t netpulse-frontend:v1 ./frontend
docker build -t netpulse-poller:v1 ./poller
docker compose up -d
docker compose ps
curl http://localhost:8000/health
```

Open `http://localhost:8080`. Stop the stack with `docker compose down`.

## Minikube

```bash
minikube start --driver=docker --cpus=2 --memory=4096
kubectl get nodes
minikube image load netpulse-backend:v1
minikube image load netpulse-frontend:v1
minikube image load netpulse-poller:v1
kubectl apply -f k8s/
kubectl get pods -n netpulse -w
minikube service netpulse-frontend -n netpulse
```

## Kubernetes exercises

```bash
kubectl delete pod -n netpulse <backend-pod-name>
kubectl scale deployment netpulse-backend -n netpulse --replicas=4
kubectl logs -n netpulse -l app=netpulse-poller --tail=30
kubectl exec -it -n netpulse deploy/netpulse-backend -- /bin/sh
```

## Rolling update

```bash
docker build -t netpulse-backend:v2 ./backend
minikube image load netpulse-backend:v2
kubectl set image deployment/netpulse-backend backend=netpulse-backend:v2 -n netpulse
kubectl rollout status deployment/netpulse-backend -n netpulse
kubectl rollout undo deployment/netpulse-backend -n netpulse
```

## Cleanup

```bash
kubectl delete namespace netpulse
minikube stop
```

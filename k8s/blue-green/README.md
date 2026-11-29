# Blue-Green Deployment Guide for CampusFlow

This folder implements a Blue-Green deployment pattern using two separate Deployments (`campusflow-blue` and `campusflow-green`) and a single Kubernetes Service (`campusflow-bg-service`) whose `spec.selector.version` controls active traffic routing.

## 1. Deploy ConfigMap, Blue, Green, and Service

```powershell
kubectl apply -f k8s/base/configmap.yaml
kubectl apply -f k8s/blue-green/deployment-blue.yaml
kubectl apply -f k8s/blue-green/deployment-green.yaml
kubectl apply -f k8s/blue-green/service.yaml
```

Check pod readiness:

```powershell
kubectl get pods -l app=campusflow --show-labels
```

## 2. Verify Active Traffic (Initially Blue)

Verify via `/health` (look for `"color": "blue"` and `"version": "1.0.0-blue"`):

```powershell
kubectl port-forward service/campusflow-bg-service 8081:80
# In another terminal:
curl http://127.0.0.1:8081/health
```

## 3. Switch Traffic from Blue to Green

Patch the Service selector to route traffic to `version: green`:

```powershell
kubectl patch service campusflow-bg-service -p '{"spec":{"selector":{"app":"campusflow","version":"green"}}}'
```

Verify `/health` now returns `"color": "green"` and `"version": "1.1.0-green"`.

## 4. Instant Rollback to Blue

If an issue is detected in `green`, switch the Service selector back to `blue`:

```powershell
kubectl patch service campusflow-bg-service -p '{"spec":{"selector":{"app":"campusflow","version":"blue"}}}'
```

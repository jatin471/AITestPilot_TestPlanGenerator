# Kubernetes Deployment Guide for AI Test Pilot

## 📋 Overview

This guide covers deploying the AI Test Pilot Test Plan Generator on AWS EKS (Elastic Kubernetes Service) with automatic biweekly ChromaDB updates.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        AWS EKS Cluster                       │
│                                                              │
│  ┌──────────────┐         ┌──────────────┐                 │
│  │   Frontend   │◄────────┤  LoadBalancer│◄─── Public      │
│  │  (Streamlit) │         │   (ALB/NLB)  │     Access      │
│  │   2 replicas │         └──────────────┘                 │
│  └──────┬───────┘                                           │
│         │                                                    │
│         ▼                                                    │
│  ┌──────────────┐         ┌──────────────┐                 │
│  │   Backend    │◄────────┤  ClusterIP   │                 │
│  │   (FastAPI)  │         │   Service    │                 │
│  │   2 replicas │         └──────────────┘                 │
│  └──────┬───────┘                                           │
│         │                                                    │
│         ▼                                                    │
│  ┌──────────────────────────────────┐                      │
│  │      ChromaDB Storage (EBS)      │                      │
│  │      Persistent Volume (20GB)    │                      │
│  │                                   │                      │
│  │  ┌────────────────────────────┐  │                      │
│  │  │  CronJob: Update ChromaDB  │  │                      │
│  │  │  Schedule: Biweekly        │  │                      │
│  │  └────────────────────────────┘  │                      │
│  └──────────────────────────────────┘                      │
└─────────────────────────────────────────────────────────────┘
```

## 💰 AWS Instance Recommendations

### Recommended EC2 Instance Types for EKS Nodes

**Option 1: Cost-Optimized (Development/Small Teams)**
- **Instance Type**: `t3.xlarge` (4 vCPU, 16 GB RAM)
- **Node Count**: 2-3 nodes
- **Monthly Cost**: ~$250-375/month
- **Use Case**: Small teams, moderate usage (<100 requests/day)

**Option 2: Balanced (Production)**
- **Instance Type**: `m5.xlarge` (4 vCPU, 16 GB RAM)
- **Node Count**: 3 nodes
- **Monthly Cost**: ~$450/month
- **Use Case**: Production workloads, 100-500 requests/day

**Option 3: Performance-Optimized (High Traffic)**
- **Instance Type**: `m5.2xlarge` (8 vCPU, 32 GB RAM)
- **Node Count**: 3 nodes
- **Monthly Cost**: ~$900/month
- **Use Case**: High traffic, >500 requests/day, multiple concurrent users

### Storage Recommendations

**ChromaDB Storage (EBS Volume)**
- **Type**: `gp3` (General Purpose SSD)
- **Size**: 20-50 GB (depending on documentation size)
- **IOPS**: 3000 (default for gp3)
- **Throughput**: 125 MB/s
- **Monthly Cost**: ~$2-5/month

**Why gp3?**
- Better performance than gp2
- Cost-effective for database workloads
- Predictable performance
- Can scale IOPS independently

## 📦 Prerequisites

1. **AWS Account** with EKS access
2. **kubectl** installed and configured
3. **AWS CLI** configured
4. **eksctl** (optional, for cluster creation)
5. **Docker** for building images
6. **Container Registry** (ECR, Docker Hub, etc.)

## 🚀 Deployment Steps

### Step 1: Create EKS Cluster

```bash
# Using eksctl (recommended)
eksctl create cluster \
  --name test-plan-generator \
  --region us-east-1 \
  --nodegroup-name standard-workers \
  --node-type m5.xlarge \
  --nodes 3 \
  --nodes-min 2 \
  --nodes-max 4 \
  --managed

# Or using AWS Console / Terraform
```

### Step 2: Build and Push Docker Images

```bash
# Navigate to project root
cd /path/to/AITestPilot_TestPlanGenerator

# Build backend image
docker build -f deployment/Dockerfile.backend -t your-registry/test-plan-generator-backend:latest .

# Build frontend image
docker build -f deployment/Dockerfile.frontend -t your-registry/test-plan-generator-frontend:latest .

# Push to registry (ECR example)
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin your-account.dkr.ecr.us-east-1.amazonaws.com

docker tag test-plan-generator-backend:latest your-account.dkr.ecr.us-east-1.amazonaws.com/test-plan-generator-backend:latest
docker tag test-plan-generator-frontend:latest your-account.dkr.ecr.us-east-1.amazonaws.com/test-plan-generator-frontend:latest

docker push your-account.dkr.ecr.us-east-1.amazonaws.com/test-plan-generator-backend:latest
docker push your-account.dkr.ecr.us-east-1.amazonaws.com/test-plan-generator-frontend:latest
```

### Step 3: Update Configuration Files

**Update secrets.yaml** with your actual credentials:
```bash
# Edit the secrets file
vi deployment/kubernetes/secrets.yaml

# Or create from command line
kubectl create secret generic test-plan-generator-secrets \
  --from-literal=OPENAI_API_KEY='your-key' \
  --from-literal=CONFLUENCE_EMAIL='your-email' \
  --from-literal=CONFLUENCE_API_TOKEN='your-token' \
  --from-literal=LANGSMITH_API_KEY='your-key' \
  --from-literal=LANGSMITH_PROJECT='AITestPilot' \
  -n test-plan-generator
```

**Update deployment files** with your image registry:
```bash
# Replace 'your-registry' with your actual registry URL in:
# - backend-deployment.yaml
# - frontend-deployment.yaml
# - cronjob-chromadb-update.yaml
```

### Step 4: Deploy to Kubernetes

```bash
# Create namespace
kubectl apply -f deployment/kubernetes/namespace.yaml

# Create ConfigMap and Secrets
kubectl apply -f deployment/kubernetes/configmap.yaml
kubectl apply -f deployment/kubernetes/secrets.yaml

# Create Persistent Volume Claim
kubectl apply -f deployment/kubernetes/pvc.yaml

# Deploy Backend
kubectl apply -f deployment/kubernetes/backend-deployment.yaml

# Deploy Frontend
kubectl apply -f deployment/kubernetes/frontend-deployment.yaml

# Setup ChromaDB Update CronJob
kubectl apply -f deployment/kubernetes/cronjob-chromadb-update.yaml

# Optional: Setup Ingress (if using custom domain)
kubectl apply -f deployment/kubernetes/ingress.yaml
```

### Step 5: Initial ChromaDB Indexing

Before the application can work, you need to index the documentation:

```bash
# Run initial indexing job
kubectl run chromadb-init \
  --image=your-registry/test-plan-generator-backend:latest \
  --restart=Never \
  --namespace=test-plan-generator \
  --env="OPENAI_API_KEY=your-key" \
  --env="CHROMA_DB_PATH=/data/chroma_db" \
  --overrides='
{
  "spec": {
    "containers": [{
      "name": "chromadb-init",
      "image": "your-registry/test-plan-generator-backend:latest",
      "command": ["python3", "scrape_and_index_modules.py", "--all"],
      "volumeMounts": [{
        "name": "chromadb-storage",
        "mountPath": "/data/chroma_db"
      }],
      "envFrom": [{
        "secretRef": {
          "name": "test-plan-generator-secrets"
        }
      }]
    }],
    "volumes": [{
      "name": "chromadb-storage",
      "persistentVolumeClaim": {
        "claimName": "chromadb-pvc"
      }
    }]
  }
}'

# Monitor the indexing progress
kubectl logs -f chromadb-init -n test-plan-generator

# Clean up the job after completion
kubectl delete pod chromadb-init -n test-plan-generator
```

### Step 6: Get Public Access URL

```bash
# Get LoadBalancer URL
kubectl get service frontend-service -n test-plan-generator

# Output will show EXTERNAL-IP (may take a few minutes)
# Example: a1234567890.us-east-1.elb.amazonaws.com

# Access your application at:
# http://<EXTERNAL-IP>
```

## 🔄 ChromaDB Automatic Updates

### How It Works

The `CronJob` automatically updates ChromaDB every 2 weeks:

1. **Schedule**: Runs every Sunday at 2 AM (biweekly)
2. **Process**: Executes `scrape_and_index_modules.py --all`
3. **Storage**: Uses the same PVC as the backend
4. **No Downtime**: Backend continues serving requests during updates

### Monitoring Updates

```bash
# List CronJobs
kubectl get cronjobs -n test-plan-generator

# View CronJob details
kubectl describe cronjob chromadb-update -n test-plan-generator

# View recent jobs
kubectl get jobs -n test-plan-generator

# View logs of the latest update
kubectl logs -l app=chromadb-update -n test-plan-generator --tail=100
```

### Manual Update Trigger

```bash
# Trigger an immediate update
kubectl create job --from=cronjob/chromadb-update manual-update-$(date +%s) -n test-plan-generator

# Monitor the job
kubectl get jobs -n test-plan-generator -w
```

### Customize Update Schedule

Edit `cronjob-chromadb-update.yaml`:

```yaml
spec:
  # Weekly on Sunday at 2 AM
  schedule: "0 2 * * 0"
  
  # Biweekly (every 2 weeks)
  schedule: "0 2 * * 0/14"
  
  # Monthly on 1st at 2 AM
  schedule: "0 2 1 * *"
  
  # Daily at 2 AM
  schedule: "0 2 * * *"
```

## 📊 Monitoring and Maintenance

### Check Application Status

```bash
# Check all resources
kubectl get all -n test-plan-generator

# Check pod status
kubectl get pods -n test-plan-generator

# Check pod logs
kubectl logs -f <pod-name> -n test-plan-generator

# Check PVC status
kubectl get pvc -n test-plan-generator
```

### Scaling

```bash
# Scale frontend
kubectl scale deployment frontend --replicas=3 -n test-plan-generator

# Scale backend
kubectl scale deployment backend --replicas=3 -n test-plan-generator

# Auto-scaling (HPA)
kubectl autoscale deployment frontend --cpu-percent=70 --min=2 --max=5 -n test-plan-generator
kubectl autoscale deployment backend --cpu-percent=70 --min=2 --max=5 -n test-plan-generator
```

### Backup ChromaDB

```bash
# Create a backup job
kubectl run chromadb-backup \
  --image=busybox \
  --restart=Never \
  --namespace=test-plan-generator \
  --overrides='
{
  "spec": {
    "containers": [{
      "name": "backup",
      "image": "busybox",
      "command": ["tar", "czf", "/backup/chromadb-$(date +%Y%m%d).tar.gz", "/data/chroma_db"],
      "volumeMounts": [
        {"name": "chromadb-storage", "mountPath": "/data/chroma_db"},
        {"name": "backup-storage", "mountPath": "/backup"}
      ]
    }],
    "volumes": [
      {"name": "chromadb-storage", "persistentVolumeClaim": {"claimName": "chromadb-pvc"}},
      {"name": "backup-storage", "hostPath": {"path": "/tmp/backups"}}
    ]
  }
}'
```

## 🔒 Security Best Practices

1. **Use AWS Secrets Manager** instead of K8s secrets for production
2. **Enable Pod Security Policies**
3. **Use Network Policies** to restrict pod communication
4. **Enable HTTPS** with ACM certificates
5. **Implement RBAC** for cluster access
6. **Regular security updates** for base images

## 💡 Cost Optimization Tips

1. **Use Spot Instances** for non-critical workloads (can save 70%)
2. **Right-size instances** based on actual usage
3. **Use EBS gp3** instead of gp2 (20% cheaper)
4. **Enable Cluster Autoscaler** to scale down during low usage
5. **Use Reserved Instances** for predictable workloads (save 30-50%)
6. **Monitor with AWS Cost Explorer**

## 🐛 Troubleshooting

### Pods Not Starting

```bash
kubectl describe pod <pod-name> -n test-plan-generator
kubectl logs <pod-name> -n test-plan-generator
```

### ChromaDB Issues

```bash
# Check PVC
kubectl describe pvc chromadb-pvc -n test-plan-generator

# Check volume mount
kubectl exec -it <backend-pod> -n test-plan-generator -- ls -la /data/chroma_db
```

### LoadBalancer Not Getting External IP

```bash
# Check service
kubectl describe service frontend-service -n test-plan-generator

# Check AWS Load Balancer Controller
kubectl get pods -n kube-system | grep aws-load-balancer
```

## 📚 Additional Resources

- [AWS EKS Documentation](https://docs.aws.amazon.com/eks/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [AWS Load Balancer Controller](https://kubernetes-sigs.github.io/aws-load-balancer-controller/)
- [EBS CSI Driver](https://github.com/kubernetes-sigs/aws-ebs-csi-driver)

## 🆘 Support

For issues or questions:
1. Check application logs
2. Review K8s events
3. Check AWS CloudWatch logs
4. Review this documentation

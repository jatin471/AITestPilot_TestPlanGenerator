# AI Test Pilot - Complete Deployment Guide

## 📋 Table of Contents

1. [Quick Answers to Your Questions](#quick-answers)
2. [Kubernetes Deployment](#kubernetes-deployment)
3. [AWS Instance Sizing](#aws-instance-sizing)
4. [ChromaDB Storage Strategy](#chromadb-storage-strategy)
5. [Automatic Updates](#automatic-updates)
6. [Cost Analysis](#cost-analysis)

---

## 🎯 Quick Answers

### Q1: How to deploy on Kubernetes and expose Streamlit UI publicly?

**Answer**: Use the provided Kubernetes manifests in `deployment/kubernetes/`. The frontend service is configured as a LoadBalancer which automatically provisions an AWS ELB/ALB and provides a public IP/hostname.

**Access**: After deployment, get the public URL with:
```bash
kubectl get service frontend-service -n test-plan-generator
```

### Q2: What's the optimal AWS instance size?

**Answer**: 
- **Recommended**: `m5.xlarge` (4 vCPU, 16GB RAM) - 3 nodes
- **Cost**: ~$450/month
- **Handles**: 100-500 requests/day, multiple concurrent users
- **Alternative**: `t3.xlarge` for development (~$250/month)

### Q3: Where to store ChromaDB?

**Answer**: 
- **Storage Type**: AWS EBS (gp3) via Kubernetes PersistentVolume
- **Size**: 20-50GB
- **Location**: Mounted at `/data/chroma_db` in backend pods
- **Persistence**: Data survives pod restarts/updates
- **Shared**: All backend replicas access the same volume

### Q4: How does ChromaDB update biweekly on an instance?

**Answer**: 
- **Method**: Kubernetes CronJob
- **Schedule**: Runs every 2 weeks (configurable)
- **Process**: Automatically scrapes latest documentation and re-indexes
- **Zero Downtime**: Backend continues serving during updates
- **Monitoring**: View logs with `kubectl logs -l app=chromadb-update`

---

## 🚀 Kubernetes Deployment

### Architecture Overview

```
Internet
   ↓
AWS Load Balancer (Public IP)
   ↓
Frontend Service (Streamlit) - 2 replicas
   ↓
Backend Service (FastAPI) - 2 replicas
   ↓
ChromaDB (EBS Persistent Volume - 20GB)
   ↑
CronJob (Biweekly Updates)
```

### Prerequisites

1. AWS EKS cluster
2. kubectl configured
3. Docker images built and pushed to registry
4. AWS credentials configured

### Quick Deploy

```bash
# 1. Navigate to kubernetes directory
cd deployment/kubernetes

# 2. Make deploy script executable
chmod +x deploy.sh

# 3. Set your registry
export DOCKER_REGISTRY="your-account.dkr.ecr.us-east-1.amazonaws.com"

# 4. Update secrets with real values
vi secrets.yaml

# 5. Deploy everything
./deploy.sh all

# 6. Get public URL
kubectl get service frontend-service -n test-plan-generator
```

### Manual Deployment Steps

See `deployment/kubernetes/README.md` for detailed step-by-step instructions.

---

## 💰 AWS Instance Sizing

### Comparison Table

| Tier | Instance Type | vCPU | RAM | Nodes | Monthly Cost | Use Case |
|------|--------------|------|-----|-------|--------------|----------|
| **Development** | t3.xlarge | 4 | 16GB | 2 | ~$250 | Small teams, <100 req/day |
| **Production** ⭐ | m5.xlarge | 4 | 16GB | 3 | ~$450 | Recommended, 100-500 req/day |
| **High Traffic** | m5.2xlarge | 8 | 32GB | 3 | ~$900 | >500 req/day, many users |

### Resource Requirements per Component

**Backend (FastAPI + ChromaDB)**
- **Requests**: 1 CPU, 2GB RAM
- **Limits**: 2 CPU, 4GB RAM
- **Replicas**: 2 (for HA)

**Frontend (Streamlit)**
- **Requests**: 0.5 CPU, 1GB RAM
- **Limits**: 1 CPU, 2GB RAM
- **Replicas**: 2 (for HA)

**CronJob (Updates)**
- **Requests**: 1 CPU, 2GB RAM
- **Limits**: 2 CPU, 4GB RAM
- **Runs**: Biweekly for ~30-60 minutes

### Why m5.xlarge is Recommended

✅ **Balanced compute and memory**  
✅ **Handles AI workloads efficiently**  
✅ **Good price/performance ratio**  
✅ **Supports 2 backend + 2 frontend replicas comfortably**  
✅ **Room for CronJob execution**  
✅ **EBS-optimized by default**

### Cost Optimization Tips

1. **Use Spot Instances** for non-critical nodes (save 70%)
2. **Enable Cluster Autoscaler** to scale down during off-hours
3. **Use Reserved Instances** for 1-year commitment (save 30-40%)
4. **Right-size after monitoring** actual usage for 2 weeks
5. **Use gp3 instead of gp2** for EBS (20% cheaper, better performance)

---

## 💾 ChromaDB Storage Strategy

### Storage Architecture

```
┌─────────────────────────────────────────┐
│         AWS EBS Volume (gp3)            │
│              20-50 GB                    │
│                                          │
│  PersistentVolume (K8s)                 │
│         ↓                                │
│  PersistentVolumeClaim                  │
│         ↓                                │
│  Mounted at: /data/chroma_db            │
│         ↓                                │
│  ┌──────────────┐  ┌──────────────┐    │
│  │ Backend Pod 1│  │ Backend Pod 2│    │
│  │ (ReadWrite)  │  │ (ReadWrite)  │    │
│  └──────────────┘  └──────────────┘    │
│         ↓                                │
│  ┌──────────────────────────────┐      │
│  │  CronJob: Update ChromaDB    │      │
│  │  (Biweekly Re-indexing)      │      │
│  └──────────────────────────────┘      │
└─────────────────────────────────────────┘
```

### Why This Approach?

**✅ Persistent Storage**
- Data survives pod restarts, updates, and failures
- No data loss during deployments

**✅ Shared Access**
- All backend replicas access the same ChromaDB
- Consistent data across all pods

**✅ Automatic Backups**
- EBS snapshots can be scheduled
- Point-in-time recovery available

**✅ Scalable**
- Can increase volume size without downtime
- Can adjust IOPS/throughput as needed

### Storage Sizing Guide

| Documentation Size | Recommended Volume | Monthly Cost |
|-------------------|-------------------|--------------|
| Small (1-5 modules) | 20 GB | ~$2 |
| Medium (6-10 modules) | 30 GB | ~$3 |
| Large (11-16 modules) | 50 GB | ~$5 |
| All modules indexed | 50-100 GB | ~$5-10 |

### Storage Type: Why gp3?

| Feature | gp2 | gp3 | Winner |
|---------|-----|-----|--------|
| Base IOPS | 3 IOPS/GB | 3000 IOPS | gp3 |
| Max IOPS | 16,000 | 16,000 | Tie |
| Throughput | 250 MB/s | 125-1000 MB/s | gp3 |
| Cost | $0.10/GB | $0.08/GB | gp3 (20% cheaper) |
| Performance | Varies with size | Consistent | gp3 |

**Recommendation**: Use **gp3** for better performance and lower cost.

---

## 🔄 Automatic ChromaDB Updates

### How It Works

The system uses a **Kubernetes CronJob** to automatically update ChromaDB:

```yaml
Schedule: "0 2 * * 0/14"  # Every 2 weeks, Sunday at 2 AM
Command: python3 scrape_and_index_modules.py --all
```

### Update Process Flow

```
1. CronJob triggers (biweekly)
   ↓
2. Spins up temporary pod
   ↓
3. Mounts same ChromaDB volume
   ↓
4. Scrapes latest Harness documentation
   ↓
5. Re-indexes all modules
   ↓
6. Updates ChromaDB in-place
   ↓
7. Pod terminates
   ↓
8. Backend pods use updated data (no restart needed)
```

### Key Features

**✅ Zero Downtime**
- Backend continues serving requests during updates
- No service interruption

**✅ Automatic Scheduling**
- Runs biweekly without manual intervention
- Configurable schedule

**✅ Failure Handling**
- Failed updates don't affect existing data
- Retries on next schedule

**✅ Monitoring**
- Job history maintained (last 3 successes, 3 failures)
- Logs available for debugging

### Monitoring Updates

```bash
# Check CronJob status
kubectl get cronjobs -n test-plan-generator

# View recent jobs
kubectl get jobs -n test-plan-generator

# View logs of latest update
kubectl logs -l app=chromadb-update -n test-plan-generator --tail=100

# Describe CronJob for details
kubectl describe cronjob chromadb-update -n test-plan-generator
```

### Manual Update Trigger

```bash
# Trigger immediate update
kubectl create job --from=cronjob/chromadb-update manual-update-$(date +%s) -n test-plan-generator

# Watch progress
kubectl get jobs -n test-plan-generator -w

# View logs
kubectl logs -f job/manual-update-<timestamp> -n test-plan-generator
```

### Customize Update Schedule

Edit `cronjob-chromadb-update.yaml`:

```yaml
# Weekly (every Sunday at 2 AM)
schedule: "0 2 * * 0"

# Biweekly (every 2 weeks)
schedule: "0 2 * * 0/14"

# Monthly (1st of month at 2 AM)
schedule: "0 2 1 * *"

# Daily (every day at 2 AM)
schedule: "0 2 * * *"
```

### Update Duration

Typical update times:
- **Small (1-5 modules)**: 5-10 minutes
- **Medium (6-10 modules)**: 15-30 minutes
- **All modules (16)**: 30-60 minutes

---

## 💵 Cost Analysis

### Monthly Cost Breakdown (Production Setup)

| Component | Specification | Monthly Cost |
|-----------|--------------|--------------|
| **EKS Cluster** | Control plane | $72 |
| **EC2 Instances** | 3x m5.xlarge | $450 |
| **EBS Volume** | 50GB gp3 | $5 |
| **Load Balancer** | Application LB | $20 |
| **Data Transfer** | ~100GB/month | $10 |
| **CloudWatch** | Logs & metrics | $10 |
| **ECR** | Container registry | $5 |
| **Total** | | **~$572/month** |

### Cost Optimization Strategies

**1. Use Spot Instances (Save 70%)**
```bash
# Mix on-demand and spot instances
eksctl create nodegroup \
  --cluster test-plan-generator \
  --spot \
  --instance-types=m5.xlarge,m5a.xlarge \
  --nodes-min=2 \
  --nodes-max=4
```
**Savings**: ~$315/month → **New total: ~$330/month**

**2. Use Reserved Instances (Save 40%)**
- Commit to 1-year reserved instances
- **Savings**: ~$180/month → **New total: ~$390/month**

**3. Enable Cluster Autoscaler**
- Scale down to 2 nodes during off-hours (16 hours/day)
- **Savings**: ~$100/month → **New total: ~$470/month**

**4. Optimize Storage**
- Start with 20GB, expand as needed
- **Savings**: ~$3/month

### Cost Comparison: Cloud vs Self-Hosted

| Aspect | AWS EKS | Self-Hosted Server |
|--------|---------|-------------------|
| Initial Setup | $0 | $2,000-5,000 (hardware) |
| Monthly Cost | $330-570 | $50-100 (power, internet) |
| Maintenance | Managed | Manual |
| Scalability | Automatic | Manual hardware |
| High Availability | Built-in | Requires setup |
| Backup/DR | Automated | Manual |
| Security Updates | Automatic | Manual |
| **Best For** | Production, teams | Development, single user |

---

## 🔐 Security Considerations

### Secrets Management

**Option 1: Kubernetes Secrets** (Basic)
```bash
kubectl create secret generic test-plan-generator-secrets \
  --from-literal=OPENAI_API_KEY='your-key' \
  -n test-plan-generator
```

**Option 2: AWS Secrets Manager** (Recommended for Production)
```yaml
# Use External Secrets Operator
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
metadata:
  name: test-plan-generator-secrets
spec:
  secretStoreRef:
    name: aws-secrets-manager
  target:
    name: test-plan-generator-secrets
  data:
  - secretKey: OPENAI_API_KEY
    remoteRef:
      key: test-plan-generator/openai-key
```

### Network Security

1. **Use Security Groups** to restrict access
2. **Enable VPC** for private networking
3. **Use Network Policies** to isolate pods
4. **Enable HTTPS** with ACM certificates
5. **Implement WAF** for additional protection

---

## 📊 Monitoring & Observability

### Recommended Tools

**1. Prometheus + Grafana**
- Monitor pod metrics
- Track resource usage
- Set up alerts

**2. AWS CloudWatch**
- EKS cluster logs
- Application logs
- Custom metrics

**3. LangSmith** (Already integrated)
- Track AI model performance
- Monitor generation quality
- Debug issues

### Key Metrics to Monitor

- **Pod CPU/Memory usage**
- **Request latency**
- **Error rates**
- **ChromaDB query performance**
- **CronJob success rate**
- **Storage usage**

---

## 🆘 Troubleshooting

### Common Issues

**1. Pods Not Starting**
```bash
kubectl describe pod <pod-name> -n test-plan-generator
kubectl logs <pod-name> -n test-plan-generator
```

**2. ChromaDB Not Accessible**
```bash
# Check PVC
kubectl get pvc -n test-plan-generator
kubectl describe pvc chromadb-pvc -n test-plan-generator

# Check volume mount
kubectl exec -it <backend-pod> -n test-plan-generator -- ls -la /data/chroma_db
```

**3. LoadBalancer No External IP**
```bash
# Check service
kubectl describe service frontend-service -n test-plan-generator

# Check AWS Load Balancer Controller
kubectl get pods -n kube-system | grep aws-load-balancer
```

**4. CronJob Not Running**
```bash
# Check CronJob
kubectl get cronjobs -n test-plan-generator
kubectl describe cronjob chromadb-update -n test-plan-generator

# Check recent jobs
kubectl get jobs -n test-plan-generator
```

---

## 📚 Next Steps

1. ✅ Review this guide
2. ✅ Set up AWS EKS cluster
3. ✅ Build and push Docker images
4. ✅ Update secrets with real credentials
5. ✅ Deploy using `deploy.sh`
6. ✅ Run initial ChromaDB indexing
7. ✅ Test the application
8. ✅ Set up monitoring
9. ✅ Configure backups
10. ✅ Document your specific setup

---

## 🎓 Additional Resources

- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [AWS EKS Best Practices](https://aws.github.io/aws-eks-best-practices/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Streamlit Deployment Guide](https://docs.streamlit.io/knowledge-base/tutorials/deploy)

---

## 📞 Support

For questions or issues:
1. Check logs: `kubectl logs <pod-name> -n test-plan-generator`
2. Review events: `kubectl get events -n test-plan-generator`
3. Check this guide's troubleshooting section
4. Review AWS CloudWatch logs

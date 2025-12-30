# Simple Kubernetes Deployment on Single EC2 Instance

## 🎯 Overview

This is a **FREE** deployment solution for running AI Test Pilot on a single AWS EC2 instance using k3s (lightweight Kubernetes). Perfect for low usage (~10 times/month).

**No EKS, No PVC, No LoadBalancer - Just simple, cost-effective deployment!**

## 💰 Cost Breakdown

| Component | Cost |
|-----------|------|
| **EC2 t3.small** | **$0** (Free Tier eligible for 12 months) |
| **Storage (30GB)** | **$0** (30GB free tier) |
| **Data Transfer** | **$0** (1GB/month free) |
| **Total** | **$0/month** (first year) |

**Note**: t3.small (2 vCPU, 2GB RAM) is the actual free tier instance. Works well for 10 uses/month with swap space.

After free tier expires:
- **t3.small**: ~$15/month (sufficient for 10 uses/month)
- **t3.medium**: ~$30/month (more comfortable with 4GB RAM)

## 📋 What's Different from Full K8s Setup?

| Feature | Full EKS | Simple EC2 |
|---------|----------|------------|
| Kubernetes | EKS | k3s (lightweight) |
| Storage | EBS PVC | Local hostPath |
| Load Balancer | AWS ELB | NodePort |
| High Availability | Multi-node | Single node |
| Cost | $572/month | $0-30/month |
| Setup Time | 30 mins | 10 mins |
| Best For | Production | Low usage |

## 🚀 Quick Start

### Step 1: Launch EC2 Instance

**Instance Specifications:**
- **Type**: t3.small (2 vCPU, 2GB RAM) - Free tier eligible ✅
- **OS**: Ubuntu 22.04 LTS
- **Storage**: 30GB gp3
- **Security Group**: Allow ports 22 (SSH), 30080 (Streamlit)

**⚠️ Important**: t3.small has only 2GB RAM. You must add swap space for k3s + application to work properly.

**Launch via AWS Console or CLI:**
```bash
aws ec2 run-instances \
  --image-id ami-0c7217cdde317cfec \
  --instance-type t3.small \
  --key-name your-key-pair \
  --security-group-ids sg-xxxxx \
  --subnet-id subnet-xxxxx \
  --block-device-mappings '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":30,"VolumeType":"gp3"}}]' \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=test-plan-generator}]'
```

**Security Group Rules:**
```
Inbound:
- Port 22 (SSH) from your IP
- Port 30080 (HTTP) from 0.0.0.0/0 (or your IP for security)
```

### Step 2: SSH into Instance

```bash
ssh -i your-key.pem ubuntu@<EC2-PUBLIC-IP>
```

### Step 3: Add Swap Space (Required for t3.small)

```bash
# t3.small has only 2GB RAM. Add 4GB swap to handle k3s + application
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Make swap permanent
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Verify swap is active
free -h
# Should show ~4GB swap
```

**Why swap is needed:**
- k3s uses ~500MB RAM
- Backend pod needs ~1-2GB RAM
- Frontend pod needs ~500MB RAM
- Total: ~2-3GB (exceeds 2GB physical RAM)
- Swap prevents OOM (Out of Memory) errors

### Step 4: Install k3s (Lightweight Kubernetes)

```bash
# Install k3s
curl -sfL https://get.k3s.io | sh -

# Wait for k3s to be ready
sudo k3s kubectl get nodes

# Set up kubectl alias
echo "alias kubectl='sudo k3s kubectl'" >> ~/.bashrc
source ~/.bashrc

# Verify
kubectl get nodes
```

### Step 5: Install Docker

```bash
# Install Docker
sudo apt-get update
sudo apt-get install -y docker.io

# Add user to docker group
sudo usermod -aG docker ubuntu
newgrp docker

# Verify
docker --version
```

### Step 6: Clone Repository

```bash
# Install git if needed
sudo apt-get install -y git

# Clone your repository
git clone https://github.com/your-username/AITestPilot_TestPlanGenerator.git
cd AITestPilot_TestPlanGenerator/deployment/simple-k8s
```

### Step 7: Update Secrets

```bash
# Edit secrets with your API keys
nano secrets.yaml

# Update these values:
# - OPENAI_API_KEY
# - CONFLUENCE_EMAIL
# - CONFLUENCE_API_TOKEN
# - LANGSMITH_API_KEY (optional)
```

### Step 8: Deploy

```bash
# Make script executable
chmod +x deploy.sh

# Deploy everything
./deploy.sh all

# Or step by step:
./deploy.sh build   # Build Docker images
./deploy.sh deploy  # Deploy to k3s
./deploy.sh index   # Initial ChromaDB indexing (optional, can do later)
```

### Step 9: Access Application

```bash
# Get your EC2 public IP
curl http://169.254.169.254/latest/meta-data/public-ipv4

# Access at:
# http://<EC2-PUBLIC-IP>:30080
```

## 📊 Resource Usage

**For 10 uses/month:**
- **CPU**: <10% average
- **Memory**: ~2GB used
- **Storage**: ~5-10GB (ChromaDB)
- **Network**: <1GB/month

## 🔄 ChromaDB Updates

### Automatic Biweekly Updates

The CronJob runs every 2 weeks to update ChromaDB:

```bash
# Check CronJob status
kubectl get cronjobs -n test-plan-generator

# View recent jobs
kubectl get jobs -n test-plan-generator

# View logs
kubectl logs -l app=chromadb-update -n test-plan-generator
```

### Manual Update

```bash
# Trigger immediate update
kubectl create job --from=cronjob/chromadb-update manual-update-$(date +%s) -n test-plan-generator

# Monitor
kubectl logs -f job/manual-update-<timestamp> -n test-plan-generator
```

### Initial Indexing

```bash
# If you skipped during deployment, run:
kubectl run chromadb-init \
  --image=test-plan-generator-backend:latest \
  --image-pull-policy=Never \
  --restart=Never \
  --namespace=test-plan-generator \
  --overrides='{
    "spec": {
      "containers": [{
        "name": "chromadb-init",
        "image": "test-plan-generator-backend:latest",
        "imagePullPolicy": "Never",
        "command": ["python3", "scrape_and_index_modules.py", "--all"],
        "volumeMounts": [{
          "name": "chromadb-storage",
          "mountPath": "/app/chroma_db"
        }],
        "envFrom": [{
          "secretRef": {
            "name": "test-plan-generator-secrets"
          }
        }]
      }],
      "volumes": [{
        "name": "chromadb-storage",
        "hostPath": {
          "path": "/data/chromadb",
          "type": "DirectoryOrCreate"
        }
      }]
    }
  }'

# Monitor progress
kubectl logs -f chromadb-init -n test-plan-generator

# Clean up after completion
kubectl delete pod chromadb-init -n test-plan-generator
```

## 💾 Data Persistence

**ChromaDB Location**: `/data/chromadb` on EC2 instance

**Backup ChromaDB:**
```bash
# Create backup
sudo tar -czf chromadb-backup-$(date +%Y%m%d).tar.gz /data/chromadb

# Copy to S3 (optional)
aws s3 cp chromadb-backup-*.tar.gz s3://your-bucket/backups/

# Restore from backup
sudo tar -xzf chromadb-backup-20241230.tar.gz -C /
```

## 🔧 Management Commands

### View Application Status

```bash
# All resources
kubectl get all -n test-plan-generator

# Pods
kubectl get pods -n test-plan-generator

# Services
kubectl get services -n test-plan-generator

# Logs
kubectl logs -f <pod-name> -n test-plan-generator
```

### Restart Application

```bash
# Restart backend
kubectl rollout restart deployment backend -n test-plan-generator

# Restart frontend
kubectl rollout restart deployment frontend -n test-plan-generator
```

### Scale (if needed)

```bash
# Scale up (if you get more usage)
kubectl scale deployment backend --replicas=2 -n test-plan-generator
kubectl scale deployment frontend --replicas=2 -n test-plan-generator
```

### Stop Application (save costs)

```bash
# Scale down to 0 (stops pods but keeps config)
kubectl scale deployment backend --replicas=0 -n test-plan-generator
kubectl scale deployment frontend --replicas=0 -n test-plan-generator

# Scale back up when needed
kubectl scale deployment backend --replicas=1 -n test-plan-generator
kubectl scale deployment frontend --replicas=1 -n test-plan-generator
```

### Uninstall

```bash
# Delete all resources
kubectl delete namespace test-plan-generator

# Or delete individually
kubectl delete -f frontend-deployment.yaml
kubectl delete -f backend-deployment.yaml
kubectl delete -f cronjob-chromadb-update.yaml
kubectl delete -f configmap.yaml
kubectl delete -f secrets.yaml
kubectl delete -f namespace.yaml
```

## 🐛 Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl describe pod <pod-name> -n test-plan-generator

# Check logs
kubectl logs <pod-name> -n test-plan-generator

# Common issues:
# 1. Image not found - rebuild with: ./deploy.sh build
# 2. Secrets not set - update secrets.yaml
# 3. Port conflict - check if port 30080 is available
```

### Cannot Access Application

```bash
# Check service
kubectl get service frontend-service -n test-plan-generator

# Check security group
# - Port 30080 must be open in EC2 security group

# Check if pods are running
kubectl get pods -n test-plan-generator

# Test locally on EC2
curl http://localhost:30080
```

### ChromaDB Issues

```bash
# Check directory permissions
ls -la /data/chromadb

# Fix permissions if needed
sudo chmod -R 777 /data/chromadb

# Check if data exists
ls -la /data/chromadb/

# Re-run indexing
kubectl run chromadb-init --image=test-plan-generator-backend:latest ...
```

### Out of Memory

```bash
# Check memory usage
free -h

# If needed, upgrade to t3.large (8GB RAM)
# Or add swap space:
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

## 📈 Monitoring

### Basic Monitoring

```bash
# CPU and memory usage
kubectl top pods -n test-plan-generator

# Node resources
kubectl top nodes

# System resources
htop  # Install with: sudo apt-get install htop
```

### Application Logs

```bash
# Backend logs
kubectl logs -f deployment/backend -n test-plan-generator

# Frontend logs
kubectl logs -f deployment/frontend -n test-plan-generator

# All logs
kubectl logs -f -l app=backend -n test-plan-generator
kubectl logs -f -l app=frontend -n test-plan-generator
```

## 🔒 Security Best Practices

1. **Restrict Security Group**: Only allow port 30080 from your IP
2. **Use SSH Key**: Never use password authentication
3. **Keep Updated**: Regularly update Ubuntu and k3s
4. **Rotate Secrets**: Change API keys periodically
5. **Enable Firewall**: Use ufw for additional security

```bash
# Enable firewall
sudo ufw allow 22/tcp
sudo ufw allow 30080/tcp
sudo ufw enable
```

## 💡 Cost Optimization Tips

1. **Stop when not in use**: Scale to 0 replicas
2. **Use t3.small after free tier**: Sufficient for 10 uses/month
3. **Schedule stop/start**: Use cron to stop instance at night
4. **Use Spot Instance**: Save 70% (may be interrupted)
5. **Delete when not needed**: Terminate instance completely

### Auto Stop/Start Script

```bash
# Stop instance at 8 PM
0 20 * * * aws ec2 stop-instances --instance-ids i-xxxxx

# Start instance at 8 AM
0 8 * * * aws ec2 start-instances --instance-ids i-xxxxx
```

## 🆙 Upgrade Path

If usage increases:

1. **t3.small → t3.medium**: More memory
2. **t3.medium → t3.large**: More CPU/memory
3. **Single instance → Full EKS**: High availability, auto-scaling

## 📚 Additional Resources

- [k3s Documentation](https://docs.k3s.io/)
- [AWS EC2 Free Tier](https://aws.amazon.com/free/)
- [Kubernetes Basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/)

## 🎉 Summary

This setup gives you:
- ✅ **FREE** for first year (AWS free tier)
- ✅ **Simple** deployment (10 minutes)
- ✅ **Automatic** ChromaDB updates (biweekly)
- ✅ **Public access** via EC2 IP
- ✅ **Persistent** data storage
- ✅ **Easy** to manage and monitor

Perfect for **10 uses/month** with minimal cost!

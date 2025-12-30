# 🎉 FREE Deployment Guide - Single EC2 Instance

## 💰 Total Cost: $0/month (First Year)

Perfect for **10 uses/month** - No EKS, No PVC, No LoadBalancer needed!

---

## 🎯 Quick Summary

| What | How | Cost |
|------|-----|------|
| **Compute** | AWS EC2 t3.small (Free Tier) | $0 |
| **Storage** | 30GB local disk (Free Tier) | $0 |
| **Kubernetes** | k3s (lightweight) | $0 |
| **Load Balancer** | NodePort (no ELB) | $0 |
| **Database** | ChromaDB on local disk | $0 |
| **Total** | | **$0/month** |

**Note**: t3.small (2 vCPU, 2GB RAM) is the free tier instance. It works for 10 uses/month but requires swap space.

After 12 months free tier:
- **t3.small**: ~$15/month (sufficient for 10 uses/month)
- **t3.medium**: ~$30/month (more comfortable, 4GB RAM)

---

## 🚀 5-Minute Setup

### 1. Launch EC2 Instance

**Via AWS Console:**
1. Go to EC2 → Launch Instance
2. Choose **Ubuntu 22.04 LTS**
3. Select **t3.small** (2 vCPU, 2GB RAM - Free tier eligible)
4. Storage: **30GB gp3**
5. Security Group: Allow ports **22** (SSH) and **30080** (HTTP)
6. Launch!

**⚠️ Important**: t3.small has only 2GB RAM. You'll need to add swap space (see step 3).

**Via AWS CLI:**
```bash
aws ec2 run-instances \
  --image-id ami-0c7217cdde317cfec \
  --instance-type t3.small \
  --key-name your-key \
  --security-group-ids sg-xxxxx \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=test-plan-generator}]'
```

### 2. SSH into Instance

```bash
ssh -i your-key.pem ubuntu@<EC2-PUBLIC-IP>
```

### 3. Add Swap Space (Required for t3.small)

```bash
# t3.small has only 2GB RAM, add 4GB swap for k3s + application
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Verify
free -h
```

### 4. Run One-Line Setup

```bash
# Install everything and deploy
curl -fsSL https://raw.githubusercontent.com/your-repo/main/deployment/simple-k8s/quick-setup.sh | bash
```

**Or manual setup:**

```bash
# Install k3s
curl -sfL https://get.k3s.io | sh -
echo "alias kubectl='sudo k3s kubectl'" >> ~/.bashrc
source ~/.bashrc

# Install Docker
sudo apt-get update && sudo apt-get install -y docker.io git
sudo usermod -aG docker ubuntu && newgrp docker

# Clone and deploy
git clone https://github.com/your-repo/AITestPilot_TestPlanGenerator.git
cd AITestPilot_TestPlanGenerator/deployment/simple-k8s

# Update secrets
nano secrets.yaml  # Add your API keys

# Deploy
chmod +x deploy.sh
./deploy.sh all
```

### 5. Access Application

```bash
# Get your EC2 public IP
curl http://169.254.169.254/latest/meta-data/public-ipv4

# Access at: http://<EC2-IP>:30080
```

---

## 📊 What You Get

✅ **Streamlit UI** - Public access via EC2 IP:30080  
✅ **FastAPI Backend** - Handles test plan generation  
✅ **ChromaDB** - Stored locally at `/data/chromadb`  
✅ **Auto Updates** - Biweekly ChromaDB refresh via CronJob  
✅ **Persistent Data** - Survives pod restarts  
✅ **Zero Cost** - Free tier for 12 months  

---

## 🔄 ChromaDB Updates

### Automatic (Biweekly)

Kubernetes CronJob automatically updates ChromaDB every 2 weeks:

```bash
# Check status
kubectl get cronjobs -n test-plan-generator

# View logs
kubectl logs -l app=chromadb-update -n test-plan-generator
```

### Manual Update

```bash
# Trigger now
kubectl create job --from=cronjob/chromadb-update manual-update-$(date +%s) -n test-plan-generator
```

### Initial Indexing

```bash
# Run once after deployment (takes 30-60 mins)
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
          "secretRef": {"name": "test-plan-generator-secrets"}
        }]
      }],
      "volumes": [{
        "name": "chromadb-storage",
        "hostPath": {"path": "/data/chromadb", "type": "DirectoryOrCreate"}
      }]
    }
  }'

# Monitor
kubectl logs -f chromadb-init -n test-plan-generator
```

---

## 🛠️ Common Commands

```bash
# View status
kubectl get all -n test-plan-generator

# View logs
kubectl logs -f deployment/frontend -n test-plan-generator
kubectl logs -f deployment/backend -n test-plan-generator

# Restart
kubectl rollout restart deployment frontend -n test-plan-generator
kubectl rollout restart deployment backend -n test-plan-generator

# Stop (save costs when not in use)
kubectl scale deployment frontend --replicas=0 -n test-plan-generator
kubectl scale deployment backend --replicas=0 -n test-plan-generator

# Start again
kubectl scale deployment frontend --replicas=1 -n test-plan-generator
kubectl scale deployment backend --replicas=1 -n test-plan-generator
```

---

## 💾 Backup ChromaDB

```bash
# Backup
sudo tar -czf chromadb-backup-$(date +%Y%m%d).tar.gz /data/chromadb

# Restore
sudo tar -xzf chromadb-backup-20241230.tar.gz -C /
```

---

## 🔒 Security

**Security Group Rules:**
```
Inbound:
- Port 22 (SSH) - Your IP only
- Port 30080 (HTTP) - Your IP only (or 0.0.0.0/0 for public)

Outbound:
- All traffic
```

**Additional Security:**
```bash
# Enable firewall
sudo ufw allow 22/tcp
sudo ufw allow 30080/tcp
sudo ufw enable
```

---

## 💡 Cost Optimization

### For 10 Uses/Month

**Option 1: Keep Running (Recommended)**
- Cost: $0 (free tier) or $15/month (t3.small after free tier)
- Always available
- No startup delay

**Option 2: Stop When Not in Use**
- Cost: $0 (free tier) or $3/month (storage only)
- Start before use (2-3 min startup)
- Save ~80% after free tier

**Stop/Start Commands:**
```bash
# Stop instance (keeps data)
aws ec2 stop-instances --instance-ids i-xxxxx

# Start instance
aws ec2 start-instances --instance-ids i-xxxxx

# Get new IP after start
aws ec2 describe-instances --instance-ids i-xxxxx --query 'Reservations[0].Instances[0].PublicIpAddress'
```

### Auto Stop/Start Schedule

```bash
# Add to crontab (on your local machine or Lambda)
# Stop at 8 PM
0 20 * * * aws ec2 stop-instances --instance-ids i-xxxxx

# Start at 8 AM
0 8 * * * aws ec2 start-instances --instance-ids i-xxxxx
```

---

## 🐛 Troubleshooting

### Can't Access Application

1. **Check Security Group**: Port 30080 must be open
2. **Check Pods**: `kubectl get pods -n test-plan-generator`
3. **Check Service**: `kubectl get svc -n test-plan-generator`
4. **Test Locally**: `curl http://localhost:30080` (on EC2)

### Pods Not Starting

```bash
# Check status
kubectl describe pod <pod-name> -n test-plan-generator

# Check logs
kubectl logs <pod-name> -n test-plan-generator

# Rebuild images
cd /home/ubuntu/AITestPilot_TestPlanGenerator
docker build -f deployment/Dockerfile.backend -t test-plan-generator-backend:latest .
docker build -f deployment/Dockerfile.frontend -t test-plan-generator-frontend:latest .
kubectl rollout restart deployment backend frontend -n test-plan-generator
```

### Out of Memory

```bash
# Add swap space
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

---

## 📈 When to Upgrade

| Usage | Recommendation | Cost |
|-------|---------------|------|
| **<10/month** | t3.small | $15/month |
| **10-50/month** | t3.medium | $30/month |
| **50-100/month** | t3.large | $60/month |
| **>100/month** | Full EKS setup | $300+/month |

---

## 📚 Full Documentation

For detailed instructions, see:
- `deployment/simple-k8s/README.md` - Complete setup guide
- `deployment/DEPLOYMENT_GUIDE.md` - Full EKS deployment (if you scale up)

---

## ✅ Checklist

- [ ] Launch EC2 t3.medium instance
- [ ] Configure security group (ports 22, 30080)
- [ ] SSH into instance
- [ ] Install k3s and Docker
- [ ] Clone repository
- [ ] Update secrets.yaml with API keys
- [ ] Run `./deploy.sh all`
- [ ] Access at http://EC2-IP:30080
- [ ] Run initial ChromaDB indexing
- [ ] Test with a sample PRD

---

## 🎉 You're Done!

Your AI Test Pilot is now running **FREE** on AWS!

**Access**: `http://<EC2-IP>:30080`

**Cost**: $0/month (first year), then $15-30/month

**Perfect for**: 10 uses/month with automatic biweekly updates!

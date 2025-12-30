# Resource Requirements Guide - t3.small (2GB RAM)

## ✅ Yes, t3.small Works!

**t3.small** (2 vCPU, 2GB RAM) is the actual AWS free tier instance and **will work** for your use case (10 uses/month), but you need to configure it properly.

---

## 📊 Memory Breakdown

### Without Swap (❌ Will Fail)

| Component | RAM Usage |
|-----------|-----------|
| Ubuntu OS | ~300MB |
| k3s | ~500MB |
| Backend pod | ~1-2GB |
| Frontend pod | ~500MB |
| **Total** | **~2.3-3.3GB** |
| **Available** | **2GB** |
| **Result** | **OOM Errors** ❌ |

### With 4GB Swap (✅ Works)

| Component | RAM Usage | Location |
|-----------|-----------|----------|
| Ubuntu OS | ~300MB | Physical RAM |
| k3s | ~500MB | Physical RAM |
| Backend pod | ~1-2GB | RAM + Swap |
| Frontend pod | ~500MB | RAM + Swap |
| **Total** | **~2.3-3.3GB** | **2GB RAM + 4GB Swap** |
| **Result** | **Works Fine** ✅ |

---

## 🔧 Required: Add Swap Space

```bash
# Create 4GB swap file
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Make permanent
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Verify
free -h
```

**Expected output:**
```
              total        used        free      shared  buff/cache   available
Mem:           1.9Gi       1.2Gi       200Mi        10Mi       500Mi       600Mi
Swap:          4.0Gi       800Mi       3.2Gi
```

---

## ⚡ Performance Expectations

### With t3.small + Swap

| Metric | Performance |
|--------|-------------|
| **Startup Time** | 2-3 minutes |
| **Test Plan Generation** | 30-60 seconds |
| **UI Responsiveness** | Good (slight delay on first load) |
| **Concurrent Users** | 1-2 (perfect for 10 uses/month) |
| **ChromaDB Indexing** | 45-90 minutes (one-time) |
| **Biweekly Updates** | 45-90 minutes (automatic) |

### Limitations

❌ **Not suitable for:**
- High concurrent usage (>2 users)
- Frequent usage (>50 times/month)
- Real-time requirements (<5 second response)

✅ **Perfect for:**
- Low usage (10 times/month) ✅
- Single user at a time ✅
- Acceptable 30-60s generation time ✅
- Cost-conscious deployment ✅

---

## 🎯 Resource Optimization

### Reduce Memory Usage

The deployment is already optimized for t3.small:

**Backend Pod:**
```yaml
resources:
  requests:
    memory: "1Gi"    # Minimum needed
    cpu: "500m"      # Half a CPU
  limits:
    memory: "2Gi"    # Can use swap if needed
    cpu: "1000m"     # One full CPU max
```

**Frontend Pod:**
```yaml
resources:
  requests:
    memory: "512Mi"  # Minimum needed
    cpu: "250m"      # Quarter CPU
  limits:
    memory: "1Gi"    # Can use swap if needed
    cpu: "500m"      # Half CPU max
```

### Single Replicas

```yaml
replicas: 1  # Only 1 pod each (not 2)
```

This saves ~1.5GB RAM compared to 2 replicas each.

---

## 🔍 Monitoring Resources

### Check Memory Usage

```bash
# Overall system
free -h

# Per pod
kubectl top pods -n test-plan-generator

# Detailed pod info
kubectl describe pod <pod-name> -n test-plan-generator
```

### Signs of Memory Issues

**Symptoms:**
- Pods restarting frequently
- "OOMKilled" in pod status
- Slow response times
- Pods stuck in "Pending" state

**Check:**
```bash
# Check pod status
kubectl get pods -n test-plan-generator

# Check events
kubectl get events -n test-plan-generator --sort-by='.lastTimestamp'

# Check pod details
kubectl describe pod <pod-name> -n test-plan-generator | grep -A 5 "State"
```

**Fix:**
```bash
# If no swap, add it
sudo swapon --show  # Check if swap exists
# If empty, add swap (see above)

# If swap exists but still issues, increase it to 6GB
sudo swapoff /swapfile
sudo fallocate -l 6G /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---

## 📈 When to Upgrade

| Usage Pattern | Recommendation |
|---------------|----------------|
| **<10 uses/month** | t3.small ✅ |
| **10-30 uses/month** | t3.small (fine) |
| **30-50 uses/month** | t3.medium (4GB RAM) |
| **>50 uses/month** | t3.large (8GB RAM) |
| **Multiple concurrent users** | t3.large or higher |

### Upgrade Command

```bash
# Stop instance
aws ec2 stop-instances --instance-ids i-xxxxx

# Change instance type
aws ec2 modify-instance-attribute \
  --instance-id i-xxxxx \
  --instance-type t3.medium

# Start instance
aws ec2 start-instances --instance-ids i-xxxxx
```

---

## 💡 Cost Comparison

| Instance | vCPU | RAM | Free Tier | After Free Tier |
|----------|------|-----|-----------|-----------------|
| **t3.small** | 2 | 2GB | ✅ Yes | $15/month |
| **t3.medium** | 2 | 4GB | ❌ No | $30/month |
| **t3.large** | 2 | 8GB | ❌ No | $60/month |

**For 10 uses/month**: t3.small is perfect! 🎯

---

## 🐛 Troubleshooting

### Pod OOMKilled

```bash
# Check if swap is active
free -h

# If no swap, add it
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Restart pods
kubectl rollout restart deployment backend frontend -n test-plan-generator
```

### Slow Performance

```bash
# Check CPU usage
top

# Check if swap is being heavily used
free -h

# If swap usage >80%, consider upgrading to t3.medium
# Or reduce concurrent usage
```

### k3s Won't Start

```bash
# Check memory
free -h

# If no swap, add it first
# Then restart k3s
sudo systemctl restart k3s
```

---

## ✅ Summary

**Yes, t3.small (2 vCPU, 2GB RAM) works perfectly for your use case!**

**Requirements:**
1. ✅ Add 4GB swap space (mandatory)
2. ✅ Use single replicas (already configured)
3. ✅ Limit to 1-2 concurrent users
4. ✅ Accept 30-60s generation time

**Benefits:**
- 💰 **FREE** for 12 months
- 💰 **$15/month** after free tier
- ✅ Perfect for 10 uses/month
- ✅ Automatic ChromaDB updates
- ✅ Persistent data storage

**When to upgrade:**
- Usage >50 times/month
- Need faster response times
- Multiple concurrent users
- Frequent OOM errors despite swap

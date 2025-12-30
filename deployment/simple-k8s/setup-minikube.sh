#!/bin/bash

# Install Minikube and Standard Kubernetes on EC2
# This replaces k3s with standard Kubernetes

set -e

echo "🚀 Installing Minikube (Standard Kubernetes)"
echo "============================================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running on Ubuntu
if [ ! -f /etc/lsb-release ]; then
    log_error "This script is designed for Ubuntu. Please adjust for your OS."
    exit 1
fi

log_info "Step 1: Installing Docker..."
sudo apt-get update
sudo apt-get install -y docker.io
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker $USER
log_info "Docker installed ✓"

log_info "Step 2: Installing kubectl..."
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
rm kubectl
log_info "kubectl installed ✓"

log_info "Step 3: Installing Minikube..."
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube
rm minikube-linux-amd64
log_info "Minikube installed ✓"

log_info "Step 4: Starting Minikube cluster..."
# Start minikube with docker driver and configure for t3.small (2 vCPU, 2GB RAM)
minikube start \
    --driver=docker \
    --cpus=2 \
    --memory=1800mb \
    --disk-size=20gb \
    --kubernetes-version=stable

log_info "Minikube cluster started ✓"

log_info "Step 5: Configuring kubectl..."
# Minikube automatically configures kubectl
kubectl config use-context minikube
log_info "kubectl configured ✓"

log_info "Step 6: Verifying installation..."
kubectl get nodes
kubectl cluster-info

echo ""
echo "========================================"
echo "✅ Minikube Setup Complete!"
echo "========================================"
echo ""
echo "Kubernetes cluster is ready!"
echo ""
echo "Useful commands:"
echo "  kubectl get nodes"
echo "  kubectl get pods -A"
echo "  minikube status"
echo "  minikube dashboard  # Web UI"
echo ""
echo "Next steps:"
echo "  1. Exit and re-login (or run: newgrp docker)"
echo "  2. cd ~/AITestPilot_TestPlanGenerator/deployment/simple-k8s"
echo "  3. Update secrets.yaml with your API keys"
echo "  4. Run: ./deploy.sh deploy"
echo ""

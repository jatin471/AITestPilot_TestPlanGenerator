#!/bin/bash

# AI Test Pilot - Simple K8s Deployment Script for Single EC2 Instance
# No EKS, No PVC, No LoadBalancer - Just local storage and NodePort

set -e

echo "🚀 AI Test Pilot - Simple Kubernetes Deployment"
echo "================================================"

NAMESPACE="test-plan-generator"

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

check_prerequisites() {
    log_info "Checking prerequisites..."
    
    if ! command -v kubectl &> /dev/null; then
        log_error "kubectl not found. Please install kubectl."
        exit 1
    fi
    
    if ! command -v docker &> /dev/null; then
        log_error "docker not found. Please install docker."
        exit 1
    fi
    
    log_info "Prerequisites check passed ✓"
}

build_images() {
    log_info "Building Docker images locally..."
    
    cd ../..
    
    docker build -f deployment/Dockerfile.backend -t test-plan-generator-backend:latest .
    docker build -f deployment/Dockerfile.frontend -t test-plan-generator-frontend:latest .
    
    log_info "Images built successfully ✓"
}

create_chromadb_directory() {
    log_info "Creating ChromaDB directory..."
    
    sudo mkdir -p /data/chromadb
    sudo chmod 777 /data/chromadb
    
    log_info "ChromaDB directory created at /data/chromadb ✓"
}

deploy_kubernetes() {
    log_info "Deploying to Kubernetes..."
    
    # Create namespace
    kubectl apply -f namespace.yaml
    
    # Create ConfigMap
    kubectl apply -f configmap.yaml
    
    # Check if secrets exist
    if kubectl get secret test-plan-generator-secrets -n ${NAMESPACE} &> /dev/null; then
        log_warn "Secrets already exist, skipping..."
    else
        log_warn "Please update secrets.yaml with your credentials first!"
        read -p "Have you updated secrets.yaml? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            kubectl apply -f secrets.yaml
        else
            log_error "Please update secrets.yaml and run again"
            exit 1
        fi
    fi
    
    # Deploy Backend
    kubectl apply -f backend-deployment.yaml
    
    # Deploy Frontend
    kubectl apply -f frontend-deployment.yaml
    
    # Deploy CronJob
    kubectl apply -f cronjob-chromadb-update.yaml
    
    log_info "Kubernetes resources deployed ✓"
}

wait_for_pods() {
    log_info "Waiting for pods to be ready..."
    
    kubectl wait --for=condition=ready pod -l app=backend -n ${NAMESPACE} --timeout=300s || true
    kubectl wait --for=condition=ready pod -l app=frontend -n ${NAMESPACE} --timeout=300s || true
    
    log_info "Checking pod status..."
    kubectl get pods -n ${NAMESPACE}
}

initial_chromadb_index() {
    log_info "Running initial ChromaDB indexing..."
    log_warn "This will take 30-60 minutes. You can skip and run later."
    read -p "Run initial indexing now? (y/n) " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        kubectl run chromadb-init \
            --image=test-plan-generator-backend:latest \
            --image-pull-policy=Never \
            --restart=Never \
            --namespace=${NAMESPACE} \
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
        
        log_info "Indexing started. Monitor with: kubectl logs -f chromadb-init -n ${NAMESPACE}"
        log_info "After completion, delete pod with: kubectl delete pod chromadb-init -n ${NAMESPACE}"
    else
        log_info "Skipped. Run manually later with the command above."
    fi
}

get_access_info() {
    log_info "Getting access information..."
    
    echo ""
    echo "========================================"
    echo "Deployment Complete! 🎉"
    echo "========================================"
    echo ""
    
    # Get EC2 public IP
    EXTERNAL_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null || echo "UNKNOWN")
    
    if [ "$EXTERNAL_IP" != "UNKNOWN" ]; then
        echo "Access your application at:"
        echo "  http://${EXTERNAL_IP}:30080"
        echo ""
        echo "⚠️  Make sure EC2 Security Group allows inbound traffic on port 30080"
    else
        echo "Get your EC2 public IP and access at:"
        echo "  http://<EC2-PUBLIC-IP>:30080"
        echo ""
        echo "⚠️  Make sure EC2 Security Group allows inbound traffic on port 30080"
    fi
    
    echo ""
    echo "Useful commands:"
    echo "  kubectl get all -n ${NAMESPACE}"
    echo "  kubectl logs -f <pod-name> -n ${NAMESPACE}"
    echo "  kubectl describe pod <pod-name> -n ${NAMESPACE}"
    echo "  minikube service frontend-service -n ${NAMESPACE} --url"
    echo ""
    echo "ChromaDB location: /data/chromadb"
    echo ""
}

# Main execution
main() {
    case "${1:-all}" in
        check)
            check_prerequisites
            ;;
        build)
            check_prerequisites
            build_images
            ;;
        deploy)
            create_chromadb_directory
            deploy_kubernetes
            wait_for_pods
            get_access_info
            ;;
        index)
            initial_chromadb_index
            ;;
        all)
            check_prerequisites
            build_images
            create_chromadb_directory
            deploy_kubernetes
            wait_for_pods
            initial_chromadb_index
            get_access_info
            ;;
        *)
            echo "Usage: $0 {check|build|deploy|index|all}"
            echo ""
            echo "Commands:"
            echo "  check  - Check prerequisites"
            echo "  build  - Build Docker images"
            echo "  deploy - Deploy to Kubernetes"
            echo "  index  - Run initial ChromaDB indexing"
            echo "  all    - Run all steps (default)"
            exit 1
            ;;
    esac
}

main "$@"

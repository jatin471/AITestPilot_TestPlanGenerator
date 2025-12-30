#!/bin/bash

# AI Test Pilot - Kubernetes Deployment Script
# This script automates the deployment process

set -e

echo "🚀 AI Test Pilot - Kubernetes Deployment"
echo "========================================"

# Configuration
NAMESPACE="test-plan-generator"
REGISTRY="${DOCKER_REGISTRY:-your-registry}"
REGION="${AWS_REGION:-us-east-1}"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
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
    log_info "Building Docker images..."
    
    cd ../..
    
    docker build -f deployment/Dockerfile.backend -t ${REGISTRY}/test-plan-generator-backend:latest .
    docker build -f deployment/Dockerfile.frontend -t ${REGISTRY}/test-plan-generator-frontend:latest .
    
    log_info "Images built successfully ✓"
}

push_images() {
    log_info "Pushing images to registry..."
    
    docker push ${REGISTRY}/test-plan-generator-backend:latest
    docker push ${REGISTRY}/test-plan-generator-frontend:latest
    
    log_info "Images pushed successfully ✓"
}

deploy_kubernetes() {
    log_info "Deploying to Kubernetes..."
    
    # Create namespace
    kubectl apply -f namespace.yaml
    
    # Create ConfigMap and Secrets
    kubectl apply -f configmap.yaml
    
    if kubectl get secret test-plan-generator-secrets -n ${NAMESPACE} &> /dev/null; then
        log_warn "Secrets already exist, skipping..."
    else
        log_warn "Please create secrets manually or apply secrets.yaml after updating with real values"
        log_warn "kubectl apply -f secrets.yaml"
    fi
    
    # Create PVC
    kubectl apply -f pvc.yaml
    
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
    
    kubectl wait --for=condition=ready pod -l app=backend -n ${NAMESPACE} --timeout=300s
    kubectl wait --for=condition=ready pod -l app=frontend -n ${NAMESPACE} --timeout=300s
    
    log_info "All pods are ready ✓"
}

get_access_url() {
    log_info "Getting access URL..."
    
    echo ""
    echo "========================================"
    echo "Deployment Complete! 🎉"
    echo "========================================"
    echo ""
    
    EXTERNAL_IP=$(kubectl get service frontend-service -n ${NAMESPACE} -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')
    
    if [ -z "$EXTERNAL_IP" ]; then
        log_warn "LoadBalancer is being provisioned. This may take a few minutes."
        echo "Run this command to check status:"
        echo "  kubectl get service frontend-service -n ${NAMESPACE}"
    else
        echo "Access your application at:"
        echo "  http://${EXTERNAL_IP}"
    fi
    
    echo ""
    echo "Useful commands:"
    echo "  kubectl get all -n ${NAMESPACE}"
    echo "  kubectl logs -f <pod-name> -n ${NAMESPACE}"
    echo "  kubectl describe pod <pod-name> -n ${NAMESPACE}"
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
        push)
            push_images
            ;;
        deploy)
            deploy_kubernetes
            wait_for_pods
            get_access_url
            ;;
        all)
            check_prerequisites
            build_images
            push_images
            deploy_kubernetes
            wait_for_pods
            get_access_url
            ;;
        *)
            echo "Usage: $0 {check|build|push|deploy|all}"
            echo ""
            echo "Commands:"
            echo "  check  - Check prerequisites"
            echo "  build  - Build Docker images"
            echo "  push   - Push images to registry"
            echo "  deploy - Deploy to Kubernetes"
            echo "  all    - Run all steps (default)"
            exit 1
            ;;
    esac
}

main "$@"

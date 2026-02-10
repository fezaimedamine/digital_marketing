#!/bin/bash

# Script de démarrage rapide pour le projet WhatsApp AI Agent
# Usage: ./start.sh [api|worker|all]

set -e

echo "======================================"
echo "🚀 WhatsApp AI Agent - Quick Start"
echo "======================================"
echo ""

# Fonction pour vérifier si un service Docker est actif
check_docker_service() {
    SERVICE=$1
    if docker ps | grep -q "$SERVICE"; then
        echo "✅ $SERVICE is running"
        return 0
    else
        echo "❌ $SERVICE is not running"
        return 1
    fi
}

# Fonction pour démarrer les services Docker
start_docker_services() {
    echo "📦 Starting Docker services..."
    docker-compose up -d
    
    echo ""
    echo "⏳ Waiting for services to be ready..."
    sleep 5
    
    check_docker_service "postgres" || echo "⚠️  PostgreSQL may not be ready yet"
    check_docker_service "rabbitmq" || echo "⚠️  RabbitMQ may not be ready yet"
    echo ""
}

# Fonction pour démarrer l'API FastAPI
start_api() {
    echo "🌐 Starting FastAPI server..."
    python main.py
}

# Fonction pour démarrer le Worker
start_worker() {
    echo "⚙️  Starting RabbitMQ Worker..."
    python worker.py
}

# Vérifier l'environnement virtuel
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found!"
    echo "Creating virtual environment..."
    python -m venv venv
    
    echo "Installing dependencies..."
    source venv/bin/activate || . venv/Scripts/activate
    pip install -r requirements.txt
else
    echo "✅ Virtual environment found"
    source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null || true
fi

echo ""

# Vérifier les arguments
MODE=${1:-all}

case $MODE in
    api)
        echo "Mode: API only"
        start_docker_services
        start_api
        ;;
    worker)
        echo "Mode: Worker only"
        start_docker_services
        start_worker
        ;;
    all)
        echo "Mode: API + Worker (in separate terminals recommended)"
        start_docker_services
        echo ""
        echo "============================================="
        echo "📋 Next Steps:"
        echo "============================================="
        echo ""
        echo "1️⃣  Start API in this terminal:"
        echo "   python main.py"
        echo ""
        echo "2️⃣  Start Worker in another terminal:"
        echo "   python worker.py"
        echo ""
        echo "3️⃣  Test the API:"
        echo "   curl http://localhost:8000/health"
        echo ""
        echo "============================================="
        ;;
    *)
        echo "❌ Invalid mode: $MODE"
        echo "Usage: ./start.sh [api|worker|all]"
        exit 1
        ;;
esac

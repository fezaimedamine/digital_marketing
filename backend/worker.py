"""
Script pour démarrer le worker RabbitMQ.

Ce worker consomme les messages de la queue RabbitMQ et les traite avec l'agent IA.

Pour démarrer le worker:
    python worker.py
"""

import sys
import os

# Ajouter le répertoire parent au PYTHONPATH pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Importer et lancer le worker
from agentWhatsapp.services.RabbitMQWorker import main

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Démarrage du Worker RabbitMQ pour WhatsApp AI Agent")
    print("=" * 60)
    print()
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Worker arrêté par l'utilisateur")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erreur fatale: {e}")
        sys.exit(1)

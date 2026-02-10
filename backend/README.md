# 🤖 WhatsApp AI Agent - E-commerce Platform

Agent conversationnel IA pour WhatsApp permettant de gérer automatiquement les conversations clients, recommander des produits et suivre le parcours client (CRM).

## 📋 Table des Matières

- [Architecture](#architecture)
- [Fonctionnalités](#fonctionnalités)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Configuration](#configuration)
- [Démarrage](#démarrage)
- [Utilisation](#utilisation)
- [Structure du Projet](#structure-du-projet)

---

## 🏗️ Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│  WhatsApp   │─────▶│   FastAPI    │─────▶│  RabbitMQ   │
│  Webhook    │      │  (Webhook)   │      │   Queue     │
└─────────────┘      └──────────────┘      └──────┬──────┘
                                                   │
                                                   ▼
                                            ┌─────────────┐
                                            │   Worker    │
                                            │  (Consumer) │
                                            └──────┬──────┘
                                                   │
                    ┌──────────────────────────────┼──────────────┐
                    ▼                              ▼              ▼
             ┌─────────────┐              ┌──────────────┐  ┌─────────┐
             │  LLM Agent  │              │  PostgreSQL  │  │ WhatsApp│
             │ (LangChain) │              │  Database    │  │   API   │
             └─────────────┘              └──────────────┘  └─────────┘
```

**Composants:**
- **FastAPI**: API REST pour recevoir les webhooks WhatsApp
- **RabbitMQ**: Queue pour traiter les messages de façon asynchrone
- **Worker**: Consommateur qui traite les messages avec l'agent IA
- **PostgreSQL**: Base de données relationnelle
- **LangChain + OpenRouter**: Moteur d'IA avec accès à des outils

---

## ✨ Fonctionnalités

- ✅ **Multi-tenant**: Support de plusieurs entreprises
- ✅ **Agent IA conversationnel**: Utilise LangChain et OpenRouter
- ✅ **Gestion de produits**: Catalogue avec recherche
- ✅ **CRM intégré**: Suivi du parcours client (new → interested → contacted → converted)
- ✅ **Historique de conversation**: Contexte maintenu entre les messages
- ✅ **Traitement asynchrone**: RabbitMQ pour la scalabilité
- ✅ **Multi-canal**: Conçu pour WhatsApp, Messenger, Web

---

## 📦 Prérequis

- **Python**: 3.9 ou supérieur
- **PostgreSQL**: 14 ou supérieur
- **RabbitMQ**: 3.13 ou supérieur
- **Docker** (optionnel): Pour lancer PostgreSQL et RabbitMQ

---

## 🚀 Installation

### 1. Cloner le Projet

```bash
git clone <votre-repo>
cd digital_marketing2/backend
```

### 2. Créer un Environnement Virtuel

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Installer les Dépendances

```bash
pip install -r requirements.txt
```

### 4. Démarrer PostgreSQL et RabbitMQ avec Docker

```bash
docker-compose up -d
```

Cela démarre:
- **PostgreSQL** sur le port `5432`
- **RabbitMQ** sur le port `5672` (interface web: `15672`)

### 5. Vérifier que les Services Sont Actifs

```bash
# PostgreSQL
docker exec -it digital_marketing_postgres pg_isready -U agent

# RabbitMQ (interface web)
# Ouvrir: http://localhost:15672
# Login: admin / admin123
```

---

## ⚙️ Configuration

### 1. Fichier `.env`

Le fichier `.env` contient déjà la configuration de base:

```env
# Database
DATABASE_URL = "postgresql+psycopg2://agent:agent123@localhost:5432/digital_marketing"

# OpenRouter API
OPENROUTER_API_KEY="sk-or-v1-..."

# RabbitMQ
RABBITMQ_HOST = "localhost"
RABBITMQ_QUEUE = "whatsapp_messages"
```

### 2. Base de Données

Le schéma SQL est automatiquement créé au démarrage de PostgreSQL via `postgres/init.sql`.

Les tables créées:
- `enterprises`: Liste des entreprises/clients
- `products`: Catalogue de produits
- `product_images`: Images des produits
- `clients`: Clients finaux
- `sessions`: Sessions de conversation
- `conversation_logs`: Historique des messages
- `client_states`: États du parcours client

### 3. Ajouter une Entreprise de Test

```sql
-- Se connecter à PostgreSQL
docker exec -it digital_marketing_postgres psql -U agent -d digital_marketing

-- Insérer une entreprise
INSERT INTO enterprises (name, whatsapp_number, is_active)
VALUES ('Mon Entreprise', '216XXXXXXXX', true);

-- Ajouter quelques produits
INSERT INTO products (enterprise_id, name, description, price, stock, category)
VALUES 
  (1, 'Laptop Dell XPS 13', 'Ordinateur portable haute performance', 3500.00, 10, 'Informatique'),
  (1, 'iPhone 15 Pro', 'Smartphone dernière génération', 4200.00, 5, 'Téléphones'),
  (1, 'AirPods Pro', 'Écouteurs sans fil avec réduction de bruit', 850.00, 20, 'Audio');
```

---

## 🎯 Démarrage

### Méthode 1: Démarrage Manuel

**Terminal 1 - API FastAPI:**
```bash
python main.py
# ou
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Worker RabbitMQ:**
```bash
python worker.py
```

### Méthode 2: Démarrage avec Docker (si configuré)

```bash
docker-compose up -d
```

---

## 📡 Utilisation

### 1. Tester l'API

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Test Webhook:**
```bash
curl -X POST http://localhost:8000/webhook/test \
  -H "Content-Type: application/json" \
  -d '{
    "from": "216XXXXXXXX",
    "message": "Bonjour",
    "phone_entreprise": "216YYYYYYYY"
  }'
```

### 2. Envoyer un Message via Webhook

```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "from": "21612345678",
    "message": "Bonjour, je cherche un laptop",
    "phone_entreprise": "216XXXXXXXX"
  }'
```

**Réponse attendue:**
```json
{
  "status": "queued",
  "message": "Message en cours de traitement"
}
```

### 3. Vérifier les Logs

**Worker:**
```
Connexion à RabbitMQ sur localhost...
Worker en attente de messages...
Réponse bot: Bonjour ! Je serais ravi de vous aider à trouver un laptop. Nous avons...
```

### 4. Interface RabbitMQ

Accéder à l'interface web:
- URL: `http://localhost:15672`
- Login: `admin`
- Password: `admin123`

---

## 📂 Structure du Projet

```
backend/
├── agentWhatsapp/
│   ├── conroller/
│   │   ├── RabbitMQ.py           # Publication dans RabbitMQ
│   │   └── webhook_controller.py # Webhook (legacy)
│   ├── db/
│   │   ├── connexion.py          # Configuration DB
│   │   └── tools.py              # Fonctions DB (CRUD)
│   └── services/
│       ├── llm_service.py        # Configuration LLM
│       ├── RabbitMQWorker.py     # Worker RabbitMQ
│       ├── tools_service.py      # Outils pour l'agent IA
│       └── WhatsAppService.py    # Service principal de l'agent
├── postgres/
│   └── init.sql                  # Schéma de la base de données
├── .env                          # Variables d'environnement
├── docker-compose.yml            # Configuration Docker
├── main.py                       # Point d'entrée FastAPI
├── worker.py                     # Point d'entrée Worker
├── requirements.txt              # Dépendances Python
└── README.md                     # Ce fichier
```

---

## 🛠️ Outils de l'Agent IA

L'agent dispose de 7 outils pour interagir avec le système:

1. **tool_get_all_products**: Liste tous les produits
2. **tool_get_product_by_name**: Recherche un produit par nom
3. **tool_add_client**: Créer un nouveau client
4. **tool_get_client_by_phone**: Récupérer un client par téléphone
5. **tool_update_client_status**: Mettre à jour le statut d'un client
6. **tool_log_conversation**: Enregistrer un message
7. **tool_get_conversation_history**: Récupérer l'historique

---

## 🔧 Troubleshooting

### ❌ Erreur: `Enterprise not found`

**Cause**: Aucune entreprise avec ce numéro WhatsApp dans la DB.

**Solution**: Ajouter l'entreprise dans la base de données:
```sql
INSERT INTO enterprises (name, whatsapp_number, is_active)
VALUES ('Test Company', '216XXXXXXXX', true);
```

### ❌ Erreur: `Connection refused` (RabbitMQ)

**Cause**: RabbitMQ n'est pas démarré.

**Solution**:
```bash
docker-compose up -d rabbitmq
```

### ❌ Erreur: `Connection refused` (PostgreSQL)

**Cause**: PostgreSQL n'est pas démarré.

**Solution**:
```bash
docker-compose up -d postgres
```

---

## 📊 Monitoring

### Vérifier l'État de la Queue

```bash
# Via l'interface web
http://localhost:15672/#/queues

# Via la CLI
docker exec -it rabbitmq rabbitmqctl list_queues
```

### Voir les Logs du Worker

```bash
# Si lancé manuellement
# Les logs s'affichent dans le terminal

# Si lancé avec Docker
docker logs -f <container_name>
```

---

## 📝 Licence

Ce projet est sous licence MIT.

---

## 🤝 Contact

Pour toute question ou support, contactez l'équipe de développement.

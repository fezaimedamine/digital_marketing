# 📡 API Documentation

Documentation complète de l'API WhatsApp AI Agent.

---

## 🔗 Base URL

```
http://localhost:8000
```

---

## 📋 Endpoints

### 1. Health Check

**GET** `/health`

Vérifie que l'API fonctionne correctement.

**Response:**
```json
{
  "status": "ok"
}
```

**Exemple:**
```bash
curl http://localhost:8000/health
```

---

### 2. Root Endpoint

**GET** `/`

Retourne des informations sur l'API.

**Response:**
```json
{
  "status": "healthy",
  "service": "WhatsApp AI Agent API",
  "version": "1.0.0"
}
```

**Exemple:**
```bash
curl http://localhost:8000/
```

---

### 3. WhatsApp Webhook

**POST** `/webhook`

Reçoit les messages WhatsApp et les envoie dans la queue RabbitMQ pour traitement.

**Request Body:**
```json
{
  "from": "21612345678",
  "message": "Bonjour, je cherche un laptop",
  "phone_entreprise": "21698765432"
}
```

**Parameters:**
- `from` (string, required): Numéro de téléphone du client (format international)
- `message` (string, required): Message envoyé par le client
- `phone_entreprise` (string, required): Numéro WhatsApp de l'entreprise

**Success Response (200):**
```json
{
  "status": "queued",
  "message": "Message en cours de traitement"
}
```

**Error Responses:**

**400 - Champ manquant:**
```json
{
  "detail": "Champ 'from' manquant"
}
```

**404 - Entreprise non trouvée:**
```json
{
  "detail": "Enterprise not found for the given WhatsApp number"
}
```

**500 - Erreur serveur:**
```json
{
  "detail": "Erreur interne du serveur"
}
```

**Exemple avec curl:**
```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "from": "21612345678",
    "message": "Bonjour, je cherche un laptop",
    "phone_entreprise": "21698765432"
  }'
```

**Exemple avec Python:**
```python
import requests

url = "http://localhost:8000/webhook"
payload = {
    "from": "21612345678",
    "message": "Bonjour, je cherche un laptop",
    "phone_entreprise": "21698765432"
}

response = requests.post(url, json=payload)
print(response.json())
```

**Exemple avec JavaScript:**
```javascript
const response = await fetch('http://localhost:8000/webhook', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    from: '21612345678',
    message: 'Bonjour, je cherche un laptop',
    phone_entreprise: '21698765432'
  })
});

const data = await response.json();
console.log(data);
```

---

### 4. Test Webhook

**POST** `/webhook/test`

Endpoint de test pour vérifier le format des données sans les traiter.

**Request Body:**
```json
{
  "from": "21612345678",
  "message": "Test message",
  "phone_entreprise": "21698765432"
}
```

**Success Response (200):**
```json
{
  "status": "test_ok",
  "received_data": {
    "from": "21612345678",
    "message": "Test message",
    "phone_entreprise": "21698765432"
  },
  "message": "Test webhook réussi"
}
```

**Exemple:**
```bash
curl -X POST http://localhost:8000/webhook/test \
  -H "Content-Type: application/json" \
  -d '{
    "from": "21612345678",
    "message": "Test message",
    "phone_entreprise": "21698765432"
  }'
```

---

## 📊 Interactive Documentation

FastAPI génère automatiquement une documentation interactive avec Swagger UI et ReDoc.

### Swagger UI
```
http://localhost:8000/docs
```

### ReDoc
```
http://localhost:8000/redoc
```

Ces interfaces permettent de :
- ✅ Voir tous les endpoints disponibles
- ✅ Tester les endpoints directement depuis le navigateur
- ✅ Voir les schémas de données
- ✅ Télécharger le schéma OpenAPI

---

## 🔐 Authentification

**Version actuelle:** Aucune authentification requise (développement)

**Production:** Il est recommandé d'ajouter :
- Token-based authentication (JWT)
- API Keys pour les webhooks
- Rate limiting
- IP whitelisting

---

## 🚦 Status Codes

| Code | Description |
|------|-------------|
| 200  | Succès |
| 400  | Requête invalide (données manquantes) |
| 404  | Entreprise non trouvée |
| 500  | Erreur serveur |

---

## 🔄 Workflow Complet

```
┌─────────────┐
│  WhatsApp   │
│   Message   │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│  POST /webhook  │
│  (FastAPI)      │
└──────┬──────────┘
       │
       ▼
┌──────────────────┐
│  Validation      │
│  - from          │
│  - message       │
│  - enterprise    │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  Lookup          │
│  enterprise_id   │
│  from DB         │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  Publish to      │
│  RabbitMQ        │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  Return          │
│  {"status":      │
│   "queued"}      │
└──────────────────┘
       │
       ▼
┌──────────────────┐
│  Worker          │
│  processes msg   │
│  with AI Agent   │
└──────────────────┘
```

---

## 🧪 Scénarios de Test

### Test 1: Message Simple
```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "from": "21612345678",
    "message": "Bonjour",
    "phone_entreprise": "21698765432"
  }'
```

### Test 2: Recherche de Produit
```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "from": "21612345678",
    "message": "Je cherche un iPhone",
    "phone_entreprise": "21698765432"
  }'
```

### Test 3: Demande de Prix
```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "from": "21612345678",
    "message": "Quel est le prix du MacBook Pro?",
    "phone_entreprise": "21698765432"
  }'
```

### Test 4: Données Invalides (devrait retourner 400)
```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "from": "21612345678"
  }'
```

### Test 5: Entreprise Inexistante (devrait retourner 404)
```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "from": "21612345678",
    "message": "Test",
    "phone_entreprise": "00000000000"
  }'
```

---

## 📈 Monitoring

### Vérifier les Logs
```bash
# Logs du serveur FastAPI
# Affichés dans le terminal où main.py est lancé

# Logs du worker
# Affichés dans le terminal où worker.py est lancé
```

### Métriques RabbitMQ
```
Interface web: http://localhost:15672
Login: admin
Password: admin123
```

---

## 🛠️ Troubleshooting

### Erreur: "Enterprise not found"
**Solution:** Vérifier que l'entreprise existe dans la DB:
```sql
SELECT * FROM enterprises WHERE whatsapp_number = 'NUMERO';
```

### Erreur: Connection refused (RabbitMQ)
**Solution:** Démarrer RabbitMQ:
```bash
docker-compose up -d rabbitmq
```

### Erreur: 500 Internal Server Error
**Solution:** Vérifier les logs du serveur pour plus de détails.

---

## 📚 Ressources

- Documentation FastAPI: https://fastapi.tiangolo.com
- Documentation RabbitMQ: https://www.rabbitmq.com/documentation.html
- Documentation LangChain: https://python.langchain.com

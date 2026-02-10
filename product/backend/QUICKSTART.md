# 🎯 Guide de Démarrage Rapide

**Version:** 1.0.0  
**Dernière mise à jour:** 2026-02-07

---

## ⚡ Démarrage en 5 Minutes

### Étape 1: Prérequis
```bash
# Vérifier Python
python --version  # Doit être >= 3.9

# Vérifier Docker
docker --version
docker-compose --version
```

### Étape 2: Installation
```bash
# Créer l'environnement virtuel
python -m venv venv

# Activer (Windows)
venv\Scripts\activate

# Activer (Linux/Mac)
source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt
```

### Étape 3: Démarrer les Services
```bash
# Démarrer PostgreSQL et RabbitMQ
docker-compose up -d

# Attendre 5 secondes
timeout /t 5  # Windows
sleep 5       # Linux/Mac
```

### Étape 4: Charger les Données de Test
```bash
# Insérer les données de test
docker exec -i digital_marketing_postgres psql -U agent -d digital_marketing < postgres/test_data.sql
```

### Étape 5: Tester
```bash
# Tester la configuration
python test_setup.py
```

### Étape 6: Lancer l'Application

**Terminal 1 - API:**
```bash
python main.py
```

**Terminal 2 - Worker:**
```bash
python worker.py
```

### Étape 7: Tester l'API
```bash
# Health check
curl http://localhost:8000/health

# Test webhook
curl -X POST http://localhost:8000/webhook/test -H "Content-Type: application/json" -d "{\"from\":\"21612345678\",\"message\":\"Test\",\"phone_entreprise\":\"21612345678\"}"
```

---

## 🎯 Premier Message

```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "from": "21698765432",
    "message": "Bonjour, je cherche un laptop",
    "phone_entreprise": "21612345678"
  }'
```

**Résultat attendu:**
- API répond: `{"status": "queued"}`
- Worker traite le message
- L'agent IA répond avec les produits disponibles

---

## 📊 Interfaces Web

### API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### RabbitMQ Management
- URL: http://localhost:15672
- Login: `admin`
- Password: `admin123`

---

## 🔧 Commandes Utiles

### Base de Données
```bash
# Se connecter à PostgreSQL
docker exec -it digital_marketing_postgres psql -U agent -d digital_marketing

# Voir les entreprises
SELECT * FROM enterprises;

# Voir les produits
SELECT name, price, category FROM products ORDER BY category;

# Voir les clients
SELECT name, phone, status FROM clients;
```

### RabbitMQ
```bash
# Voir les queues
docker exec -it rabbitmq rabbitmqctl list_queues

# Purger une queue
docker exec -it rabbitmq rabbitmqctl purge_queue whatsapp_messages
```

### Docker
```bash
# Voir les logs PostgreSQL
docker logs digital_marketing_postgres

# Voir les logs RabbitMQ
docker logs rabbitmq

# Redémarrer les services
docker-compose restart

# Arrêter les services
docker-compose down

# Tout supprimer (attention!)
docker-compose down -v
```

---

## 🐛 Problèmes Courants

### ❌ "Enterprise not found"
```sql
-- Ajouter une entreprise
INSERT INTO enterprises (name, whatsapp_number, is_active)
VALUES ('Test Company', '21612345678', true);
```

### ❌ "Connection refused" (PostgreSQL)
```bash
docker-compose up -d postgres
docker logs digital_marketing_postgres
```

### ❌ "Connection refused" (RabbitMQ)
```bash
docker-compose up -d rabbitmq
docker logs rabbitmq
```

### ❌ Import errors
```bash
# Réinstaller les dépendances
pip install -r requirements.txt --force-reinstall
```

---

## 📚 Documentation

- **README.md** - Guide complet
- **API_DOCUMENTATION.md** - Documentation API
- **CORRECTIONS.md** - Rapport des corrections

---

## 🎓 Étapes Suivantes

1. ✅ Lire le README complet
2. ✅ Explorer la documentation API
3. ✅ Tester différents scénarios
4. ✅ Personnaliser l'agent IA
5. ✅ Ajouter vos propres produits

---

## 💬 Support

Pour toute question, consultez la documentation ou contactez l'équipe de développement.

---

**Bon développement ! 🚀**

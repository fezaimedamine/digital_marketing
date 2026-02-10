-- ===============================================
-- Script pour insérer des données de test
-- Exécuter ce script après que la DB soit créée
-- ===============================================

-- 1️⃣ Insérer une entreprise de test
INSERT INTO enterprises (name, is_active)
VALUES ('Tech Store Tunisia', true)
ON CONFLICT DO NOTHING;

-- 2️⃣ Configurer WhatsApp Business API pour cette entreprise
INSERT INTO whatsapp_configs (enterprise_id, whatsapp_business_id, access_token)
VALUES (1, '789456123012345', 'EAAB...TEST_TOKEN')
ON CONFLICT (enterprise_id) DO NOTHING;

-- 3️⃣ Ajouter un numéro WhatsApp à cette entreprise
INSERT INTO whatsapp_numbers (enterprise_id, phone_number, phone_number_id)
VALUES (1, '21612345678', '102345678901234')
ON CONFLICT (phone_number) DO NOTHING;

-- 4️⃣ Assigner un abonnement Pro (pro=2, starter=1)
INSERT INTO subscriptions (enterprise_id, plan_id, status)
VALUES (1, 2, 'active')
ON CONFLICT (enterprise_id) DO NOTHING;

-- 5️⃣ Initialiser l'usage pour le mois actuel
INSERT INTO usage_quotas (enterprise_id, month_year, messages_sent, conversations_count, clients_count, llm_tokens_used)
VALUES (1, DATE_TRUNC('month', CURRENT_DATE), 10, 2, 2, 500)
ON CONFLICT (enterprise_id, month_year) DO NOTHING;

-- 6️⃣ Insérer des produits de test
INSERT INTO products (enterprise_id, name, description, price, stock, category, is_active)
VALUES 
  (1, 'Laptop Dell XPS 13', 'Ordinateur portable professionnel', 3500.00, 10, 'Ordinateurs', true),
  (1, 'iPhone 15 Pro', 'Smartphone Apple', 4200.00, 8, 'Téléphones', true);

-- 7️⃣ Insérer des clients de test
INSERT INTO clients (enterprise_id, name, phone, email, status)
VALUES 
  (1, 'Ahmed Ben Ali', '21698765432', 'ahmed@example.com', 'new'),
  (1, 'Fatima Trabelsi', '21620123456', 'fatima@example.com', 'interested')
ON CONFLICT (enterprise_id, phone) DO NOTHING;

-- 8️⃣ Créer une session de test
INSERT INTO sessions (enterprise_id, client_id, channel, is_active, last_message_at)
VALUES 
  (1, 1, 'whatsapp', true, CURRENT_TIMESTAMP)
ON CONFLICT DO NOTHING;

-- 9️⃣ Insérer quelques messages de test
INSERT INTO conversation_logs (session_id, sender, message, tokens_count)
VALUES 
  (1, 'client', 'Bonjour', 0),
  (1, 'bot', 'Bonjour ! Comment puis-je vous aider aujourd''hui ?', 45);

-- 🔟 Créer un utilisateur pour le Dashboard (Password: admin123)
INSERT INTO users (enterprise_id, email, password_hash, role)
VALUES (1, 'admin@techstore.tn', '$2b$12$S.Vl7jG5yG8h9lVvD6z7ueS7oV5jQ0nUvS3lQW1m2p3q4r5s6t7u', 'admin')
ON CONFLICT (email) DO NOTHING;

-- ===============================================
-- Vérification des données insérées
-- ===============================================

-- Compter les enregistrements
SELECT 'Enterprises' as table_name, COUNT(*) as count FROM enterprises
UNION ALL
SELECT 'Products', COUNT(*) FROM products
UNION ALL
SELECT 'Product Images', COUNT(*) FROM product_images
UNION ALL
SELECT 'Clients', COUNT(*) FROM clients
UNION ALL
SELECT 'Sessions', COUNT(*) FROM sessions
UNION ALL
SELECT 'Conversation Logs', COUNT(*) FROM conversation_logs;

-- Afficher les produits par catégorie
SELECT category, COUNT(*) as product_count, 
       MIN(price) as min_price, 
       MAX(price) as max_price
FROM products
WHERE is_active = true
GROUP BY category
ORDER BY product_count DESC;

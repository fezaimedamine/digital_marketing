-- ===============================================
-- 1️⃣ Table des entreprises
-- ===============================================
CREATE TABLE enterprises (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 1.1️⃣ Table des utilisateurs (pour le Dashboard)
-- ===============================================
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    enterprise_id INT REFERENCES enterprises(id) ON DELETE CASCADE, -- NULL pour SuperAdmin
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'admin', -- superadmin, admin, agent
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 2️⃣ Table des configurations WhatsApp Business API
-- Stocke le token et l'ID de compte par entreprise
-- ===============================================
CREATE TABLE whatsapp_configs (
    id SERIAL PRIMARY KEY,
    enterprise_id INT NOT NULL REFERENCES enterprises(id) ON DELETE CASCADE,
    whatsapp_business_id VARCHAR(255), -- ID du compte business Meta
    access_token TEXT NOT NULL,         -- Token permanent ou de longue durée
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (enterprise_id)
);

-- ===============================================
-- 3️⃣ Table des numéros WhatsApp
-- Supporte plusieurs numéros par entreprise (Pro)
-- ===============================================
CREATE TABLE whatsapp_numbers (
    id SERIAL PRIMARY KEY,
    enterprise_id INT NOT NULL REFERENCES enterprises(id) ON DELETE CASCADE,
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    phone_number_id VARCHAR(255),      -- ID Meta du numéro spécifique
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 4️⃣ Table des plans (Starter, Pro)
-- ===============================================
CREATE TABLE plans (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL, -- 'starter', 'pro'
    max_messages INT DEFAULT 5000,
    max_conversations INT DEFAULT 1000,
    max_clients INT DEFAULT 1000,
    max_phone_numbers INT DEFAULT 1,
    max_llm_tokens INT DEFAULT 1000000, -- Exemple de limite
    features JSONB, -- Pour stocker des flags comme {"priority_handling": true}
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 5️⃣ Table des abonnements (Subscriptions)
-- ===============================================
CREATE TABLE subscriptions (
    id SERIAL PRIMARY KEY,
    enterprise_id INT NOT NULL REFERENCES enterprises(id) ON DELETE CASCADE,
    plan_id INT NOT NULL REFERENCES plans(id) ON DELETE RESTRICT,
    status VARCHAR(50) DEFAULT 'active', -- active, past_due, canceled
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    UNIQUE (enterprise_id)
);

-- ===============================================
-- 6️⃣ Suivi des quotas mensuels (Usage Quotas)
-- ===============================================
CREATE TABLE usage_quotas (
    id SERIAL PRIMARY KEY,
    enterprise_id INT NOT NULL REFERENCES enterprises(id) ON DELETE CASCADE,
    month_year DATE NOT NULL, -- Date tronquée au premier du mois (2024-02-01)
    messages_sent INT DEFAULT 0,
    conversations_count INT DEFAULT 0,
    clients_count INT DEFAULT 0,
    llm_tokens_used INT DEFAULT 0,
    UNIQUE (enterprise_id, month_year)
);

-- ===============================================
-- 7️⃣ Table des produits
-- ===============================================
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    enterprise_id INT NOT NULL REFERENCES enterprises(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price NUMERIC(10,2),
    stock INT,
    category VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 8️⃣ Table des images de produits
-- ===============================================
CREATE TABLE product_images (
    id SERIAL PRIMARY KEY,
    product_id INT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    image_url TEXT NOT NULL,
    image_type VARCHAR(50) DEFAULT 'main',
    alt_text VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 9️⃣ Table des clients
-- ===============================================
CREATE TABLE clients (
    id SERIAL PRIMARY KEY,
    enterprise_id INT NOT NULL REFERENCES enterprises(id) ON DELETE CASCADE,
    name VARCHAR(255),
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(255),
    status VARCHAR(50) DEFAULT 'new',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (enterprise_id, phone)
);

-- ===============================================
-- 🔟 Table des sessions
-- ===============================================
CREATE TABLE sessions (
    id SERIAL PRIMARY KEY,
    enterprise_id INT NOT NULL REFERENCES enterprises(id) ON DELETE CASCADE,
    client_id INT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    channel VARCHAR(50) DEFAULT 'whatsapp',
    is_active BOOLEAN DEFAULT TRUE,
    last_message_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 1️⃣1️⃣ Table des logs de conversation
-- ===============================================
CREATE TABLE conversation_logs (
    id SERIAL PRIMARY KEY,
    session_id INT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    sender VARCHAR(20) CHECK (sender IN ('client', 'bot', 'human')),
    message TEXT NOT NULL,
    tokens_count INT DEFAULT 0, -- Pour suivre l'usage LLM par message
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 1️⃣2️⃣ Table des rendez-vous
-- ===============================================
CREATE TABLE appointments (
    id SERIAL PRIMARY KEY,
    enterprise_id INT NOT NULL REFERENCES enterprises(id) ON DELETE CASCADE,
    client_id INT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    appointment_date TIMESTAMP NOT NULL,
    status VARCHAR(50) DEFAULT 'scheduled',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 1️⃣3️⃣ Insertion des Plans par défaut
-- ===============================================
INSERT INTO plans (name, max_messages, max_conversations, max_clients, max_phone_numbers, max_llm_tokens)
VALUES 
('starter', 5000, 1000, 1000, 1, 500000),
('pro', 25000, 5000, 10000, 3, 2000000);

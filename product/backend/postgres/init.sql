-- ===============================================
-- 1️⃣ Table des entreprises
-- Chaque entreprise représente un compte WhatsApp / client B2B
-- ===============================================
CREATE TABLE enterprises (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    whatsapp_number VARCHAR(20) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 2️⃣ Table des produits
-- Chaque produit appartient à une entreprise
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
-- 7️⃣ Table des images de produits
-- Un produit peut avoir plusieurs images
-- ===============================================
CREATE TABLE product_images (
    id SERIAL PRIMARY KEY,
    product_id INT NOT NULL REFERENCES products(id) ON DELETE CASCADE,

    image_url TEXT NOT NULL,              -- URL publique ou interne
    image_type VARCHAR(50) DEFAULT 'main', -- main, gallery, thumbnail
    alt_text VARCHAR(255),

    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);



-- ===============================================
-- 3️⃣ Table des clients
-- Chaque client appartient à une entreprise
-- Un même client peut exister dans plusieurs entreprises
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
-- 4️⃣ Table des sessions
-- Chaque session représente le contexte actif d'un client
-- Peut être WhatsApp, Web, Messenger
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
-- 5️⃣ Table des logs de conversation
-- Chaque message appartient à une session
-- Permet reconstruction du contexte IA et audit
-- ===============================================
CREATE TABLE conversation_logs (
    id SERIAL PRIMARY KEY,
    session_id INT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    sender VARCHAR(20) CHECK (sender IN ('client', 'bot', 'human')),
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================================
-- 6️⃣ Table optionnelle : suivi du parcours client (CRM)
-- ===============================================
CREATE TABLE client_states (
    id SERIAL PRIMARY KEY,
    client_id INT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    state VARCHAR(50) CHECK (state IN ('new', 'interested', 'contacted', 'converted')),
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

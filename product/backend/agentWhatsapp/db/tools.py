from sqlalchemy import text
from agentWhatsapp.db.connexion import SessionLocal
from datetime import datetime

# =========================================
# PRODUITS
# =========================================

def get_product_by_id(enterprise_id: int, product_id: int):
    """Récupérer un produit actif d'une entreprise par son ID."""
    session = SessionLocal()
    query = text("""
        SELECT * FROM products
        WHERE id = :id AND enterprise_id = :enterprise_id AND is_active = true
    """)
    result = session.execute(query, {"id": product_id, "enterprise_id": enterprise_id}).fetchone()
    session.close()
    return dict(result._mapping) if result else None

def get_product_by_name(enterprise_id: int, name: str):
    """Récupérer un produit actif d'une entreprise par son nom partiel."""
    session = SessionLocal()
    query = text("""
        SELECT * FROM products
        WHERE enterprise_id = :enterprise_id
          AND LOWER(name) LIKE LOWER(:name)
          AND is_active = true
    """)
    result = session.execute(query, {"enterprise_id": enterprise_id, "name": f"%{name}%"}).fetchone()
    session.close()
    return dict(result._mapping) if result else None

def get_all_products(enterprise_id: int):
    """Retourne tous les produits actifs d'une entreprise."""
    session = SessionLocal()
    query = text("""
        SELECT * FROM products
        WHERE enterprise_id = :enterprise_id AND is_active = true
    """)
    results = session.execute(query, {"enterprise_id": enterprise_id}).fetchall()
    session.close()
    return [dict(row._mapping) for row in results]

# =========================================
# CLIENTS
# =========================================

def add_client(enterprise_id: int, name: str, phone: str, email: str = None):
    """Ajouter un client pour une entreprise, avec statut 'new'."""
    session = SessionLocal()
    query = text("""
        INSERT INTO clients (enterprise_id, name, phone, email, status, created_at)
        VALUES (:enterprise_id, :name, :phone, :email, 'new', :created_at)
        RETURNING id
    """)
    client_id = session.execute(query, {
        "enterprise_id": enterprise_id,
        "name": name,
        "phone": phone,
        "email": email,
        "created_at": datetime.utcnow()
    }).scalar()
    session.commit()
    session.close()
    return client_id

def get_client_by_phone(enterprise_id: int, phone: str):
    """Récupérer un client par téléphone dans une entreprise spécifique."""
    session = SessionLocal()
    query = text("""
        SELECT * FROM clients
        WHERE enterprise_id = :enterprise_id AND phone = :phone
    """)
    result = session.execute(query, {"enterprise_id": enterprise_id, "phone": phone}).fetchone()
    session.close()
    return dict(result._mapping) if result else None

def update_client_status(client_id: int, status: str):
    """Mettre à jour le statut d'un client."""
    session = SessionLocal()
    query = text("""
        UPDATE clients
        SET status = :status
        WHERE id = :id
    """)
    session.execute(query, {"status": status, "id": client_id})
    session.commit()
    session.close()

# =========================================
# SESSIONS
# =========================================

def get_or_create_session(enterprise_id: int, client_id: int, channel: str = "whatsapp"):
    """Récupérer la session active d'un client ou en créer une nouvelle."""
    session = SessionLocal()
    query_select = text("""
        SELECT * FROM sessions
        WHERE enterprise_id = :enterprise_id
          AND client_id = :client_id
          AND is_active = true
        ORDER BY last_message_at DESC
        LIMIT 1
    """)
    result = session.execute(query_select, {"enterprise_id": enterprise_id, "client_id": client_id}).fetchone()

    if result:
        session_id = result.id
    else:
        query_insert = text("""
            INSERT INTO sessions (enterprise_id, client_id, channel, is_active, last_message_at, created_at)
            VALUES (:enterprise_id, :client_id, :channel, true, :last_message_at, :created_at)
            RETURNING id
        """)
        session_id = session.execute(query_insert, {
            "enterprise_id": enterprise_id,
            "client_id": client_id,
            "channel": channel,
            "last_message_at": datetime.utcnow(),
            "created_at": datetime.utcnow()
        }).scalar()
        session.commit()
    session.close()
    return session_id

def update_session_last_message(session_id: int):
    """Mettre à jour la date du dernier message d'une session."""
    session = SessionLocal()
    query = text("""
        UPDATE sessions
        SET last_message_at = :now
        WHERE id = :id
    """)
    session.execute(query, {"now": datetime.utcnow(), "id": session_id})
    session.commit()
    session.close()

# =========================================
# LOGS DE CONVERSATION
# =========================================

def log_conversation(session_id: int, message: str, sender: str):
    """Ajouter un message dans les logs d'une session."""
    session = SessionLocal()
    query = text("""
        INSERT INTO conversation_logs (session_id, message, sender)
        VALUES (:session_id, :message, :sender)
    """)
    session.execute(query, {
        "session_id": session_id,
        "message": message,
        "sender": sender  # client / bot / human
    })
    session.commit()
    session.close()
    update_session_last_message(session_id)

def get_conversation_history(session_id: int):
    """Récupérer tout l'historique d'une session."""
    session = SessionLocal()
    query = text("""
        SELECT message, sender, created_at
        FROM conversation_logs
        WHERE session_id = :session_id
        ORDER BY created_at ASC
    """)
    results = session.execute(query, {"session_id": session_id}).fetchall()
    session.close()
    return [dict(row._mapping) for row in results]

def get_entreprise_id_by_whatsapp_number(phone: str):
    """Récupérer l'ID de l'entreprise associée à un numéro WhatsApp."""
    session = SessionLocal()
    query = text("""
        SELECT enterprise_id FROM enterprises
        WHERE whatsapp_number = :phone
    """)
    result = session.execute(query, {"phone": phone}).fetchone()
    session.close()
    return result.enterprise_id if result else None

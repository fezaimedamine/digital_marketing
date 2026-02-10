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

def update_client(client_id: int, name: str = None, email: str = None, phone: str = None):
    """Mettre à jour les informations d'un client."""
    session = SessionLocal()
    
    # Construire la requête dynamiquement en fonction des champs fournis
    update_fields = []
    params = {"id": client_id}
    
    if name is not None:
        update_fields.append("name = :name")
        params["name"] = name
    if email is not None:
        update_fields.append("email = :email")
        params["email"] = email
    if phone is not None:
        update_fields.append("phone = :phone")
        params["phone"] = phone
        
    if not update_fields:
        session.close()
        return False
        
    query_str = f"UPDATE clients SET {', '.join(update_fields)} WHERE id = :id"
    
    try:
        session.execute(text(query_str), params)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        print(f"Error updating client: {e}")
        return False
    finally:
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
        session_id = result[0] # SQLAlchemy 2.0 Row access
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

def log_conversation(session_id: int, message: str, sender: str, tokens_count: int = 0):
    """Ajouter un message dans les logs d'une session avec suivi des tokens."""
    session = SessionLocal()
    query = text("""
        INSERT INTO conversation_logs (session_id, message, sender, tokens_count)
        VALUES (:session_id, :message, :sender, :tokens)
    """)
    session.execute(query, {
        "session_id": session_id,
        "message": message,
        "sender": sender,  # client / bot / human
        "tokens": tokens_count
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
    """Récupérer l'ID de l'entreprise associée à un numéro WhatsApp (via whatsapp_numbers)."""
    session = SessionLocal()
    query = text("""
        SELECT enterprise_id FROM whatsapp_numbers
        WHERE phone_number = :phone AND is_active = true
    """)
    result = session.execute(query, {"phone": phone}).fetchone()
    session.close()
    return result[0] if result else None

# =========================================
# SAAS : ABONNEMENTS ET QUOTAS
# =========================================

def get_subscription_with_plan(enterprise_id: int):
    """Récupérer l'abonnement actif et les limites du plan associé."""
    session = SessionLocal()
    query = text("""
        SELECT s.status, p.* 
        FROM subscriptions s
        JOIN plans p ON s.plan_id = p.id
        WHERE s.enterprise_id = :eid AND s.status = 'active'
    """)
    result = session.execute(query, {"eid": enterprise_id}).fetchone()
    session.close()
    return dict(result._mapping) if result else None

def get_current_usage(enterprise_id: int):
    """Récupérer l'usage pour le mois en cours."""
    session = SessionLocal()
    now = datetime.utcnow()
    first_day_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).date()
    
    query = text("""
        SELECT * FROM usage_quotas
        WHERE enterprise_id = :eid AND month_year = :month
    """)
    result = session.execute(query, {"eid": enterprise_id, "month": first_day_of_month}).fetchone()
    
    if not result:
        # Créer l'entrée pour le nouveau mois
        query_insert = text("""
            INSERT INTO usage_quotas (enterprise_id, month_year)
            VALUES (:eid, :month)
            RETURNING *
        """)
        result = session.execute(query_insert, {"eid": enterprise_id, "month": first_day_of_month}).fetchone()
        session.commit()
    
    session.close()
    return dict(result._mapping)

def increment_usage(enterprise_id: int, messages: int = 0, conversations: int = 0, clients: int = 0, llm_tokens: int = 0):
    """Incrémenter les compteurs d'usage pour le mois en cours."""
    session = SessionLocal()
    now = datetime.utcnow()
    first_day_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).date()
    
    query = text("""
        UPDATE usage_quotas
        SET messages_sent = messages_sent + :m,
            conversations_count = conversations_count + :conv,
            clients_count = clients_count + :cli,
            llm_tokens_used = llm_tokens_used + :tok
        WHERE enterprise_id = :eid AND month_year = :month
    """)
    session.execute(query, {
        "eid": enterprise_id,
        "month": first_day_of_month,
        "m": messages,
        "conv": conversations,
        "cli": clients,
        "tok": llm_tokens
    })
    session.commit()
    session.close()

def check_quota_availability(enterprise_id: int):
    """Vérifier si l'entreprise peut encore envoyer des messages ce mois-ci."""
    plan = get_subscription_with_plan(enterprise_id)
    if not plan:
        return False, "No active subscription"
        
    usage = get_current_usage(enterprise_id)
    
    if usage['messages_sent'] >= plan['max_messages']:
        return False, "Monthly message limit reached"
        
    # On peut ajouter d'autres checks ici (tokens, etc.)
    return True, "OK"

# =========================================
# CONFIGURATION WHATSAPP API
# =========================================

def get_whatsapp_config(enterprise_id: int):
    """Récupérer le token API et l'ID Business pour une entreprise."""
    session = SessionLocal()
    query = text("""
        SELECT * FROM whatsapp_configs
        WHERE enterprise_id = :eid AND is_active = true
    """)
    result = session.execute(query, {"eid": enterprise_id}).fetchone()
    session.close()
    return dict(result._mapping) if result else None

def get_whatsapp_number_details(phone: str):
    """Récupérer les détails d'un numéro spécifique (phone_number_id)."""
    session = SessionLocal()
    query = text("""
        SELECT * FROM whatsapp_numbers
        WHERE phone_number = :phone AND is_active = true
    """)
    result = session.execute(query, {"phone": phone}).fetchone()
    session.close()
    return dict(result._mapping) if result else None

# =========================================
# RENDEZ-VOUS (APPOINTMENTS)
# =========================================

def create_appointment(enterprise_id: int, client_id: int, appointment_date: str, notes: str = None):
    """Créer un nouveau rendez-vous."""
    session = SessionLocal()
    try:
        query = text("""
            INSERT INTO appointments (enterprise_id, client_id, appointment_date, notes, status)
            VALUES (:enterprise_id, :client_id, :appointment_date, :notes, 'scheduled')
            RETURNING id
        """)
        # Assurer que appointment_date est au format correct pour PostgreSQL
        # On s'attend à ce que appointment_date soit une chaîne ISO ou un objet datetime
        appointment_id = session.execute(query, {
            "enterprise_id": enterprise_id,
            "client_id": client_id,
            "appointment_date": appointment_date,
            "notes": notes
        }).scalar()
        session.commit()
        return appointment_id
    except Exception as e:
        session.rollback()
        print(f"Error creating appointment: {e}")
        return None
    finally:
        session.close()

def get_client_appointments(enterprise_id: int, client_id: int):
    """Récupérer tous les rendez-vous d'un client."""
    session = SessionLocal()
    query = text("""
        SELECT * FROM appointments
        WHERE enterprise_id = :enterprise_id AND client_id = :client_id
        ORDER BY appointment_date ASC
    """)
    results = session.execute(query, {"enterprise_id": enterprise_id, "client_id": client_id}).fetchall()
    session.close()
    return [dict(row._mapping) for row in results]

def cancel_appointment(appointment_id: int):
    """Annuler un rendez-vous."""
    session = SessionLocal()
    try:
        query = text("""
            UPDATE appointments
            SET status = 'cancelled'
            WHERE id = :id
        """)
        session.execute(query, {"id": appointment_id})
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        print(f"Error cancelling appointment: {e}")
        return False
    finally:
        session.close()

# =========================================
# DASHBOARD STATS
# =========================================

def get_dashboard_stats(enterprise_id: int):
    """Récupérer les statistiques globales pour le dashboard."""
    session = SessionLocal()
    
    # Statistiques des clients par statut
    query_clients = text("""
        SELECT status, COUNT(*) as count 
        FROM clients 
        WHERE enterprise_id = :eid 
        GROUP BY status
    """)
    client_stats = session.execute(query_clients, {"eid": enterprise_id}).fetchall()
    
    # Statistiques des rendez-vous
    query_appts = text("""
        SELECT status, COUNT(*) as count 
        FROM appointments 
        WHERE enterprise_id = :eid 
        GROUP BY status
    """)
    appt_stats = session.execute(query_appts, {"eid": enterprise_id}).fetchall()
    
    # Usage actuel
    usage = get_current_usage(enterprise_id)
    
    # Abonnement
    plan = get_subscription_with_plan(enterprise_id)
    
    session.close()
    
    return {
        "clients": [dict(row._mapping) for row in client_stats],
        "appointments": [dict(row._mapping) for row in appt_stats],
        "usage": usage,
        "plan": plan
    }

def get_recent_customers(enterprise_id: int, limit: int = 5):
    """Récupérer les derniers clients enregistrés."""
    session = SessionLocal()
    query = text("""
        SELECT * FROM clients 
        WHERE enterprise_id = :eid 
        ORDER BY created_at DESC 
        LIMIT :limit
    """)
    results = session.execute(query, {"eid": enterprise_id, "limit": limit}).fetchall()
    session.close()
    return [dict(row._mapping) for row in results]

def get_upcoming_appointments(enterprise_id: int, limit: int = 5):
    """Récupérer les prochains rendez-vous."""
    session = SessionLocal()
    query = text("""
        SELECT a.id, a.appointment_date, a.status, a.notes, c.name as client_name, c.phone as client_phone
        FROM appointments a
        JOIN clients c ON a.client_id = c.id
        WHERE a.enterprise_id = :eid AND a.appointment_date >= CURRENT_TIMESTAMP
        ORDER BY a.appointment_date ASC
        LIMIT :limit
    """)
    results = session.execute(query, {"eid": enterprise_id, "limit": limit}).fetchall()
    session.close()
    return [dict(row._mapping) for row in results]

# =========================================
# MANAGEMENT : ENTERPRISES & USERS
# =========================================

def create_enterprise(name: str):
    """Créer une nouvelle entreprise."""
    session = SessionLocal()
    query = text("INSERT INTO enterprises (name) VALUES (:name) RETURNING id")
    enterprise_id = session.execute(query, {"name": name}).scalar()
    session.commit()
    session.close()
    return enterprise_id

def list_enterprises():
    """Lister toutes les entreprises."""
    session = SessionLocal()
    query = text("SELECT * FROM enterprises ORDER BY created_at DESC")
    results = session.execute(query).fetchall()
    session.close()
    return [dict(row._mapping) for row in results]

def upsert_whatsapp_config(enterprise_id: int, access_token: str, business_id: str = None):
    """Ajouter ou mettre à jour la config WhatsApp d'une entreprise."""
    session = SessionLocal()
    query = text("""
        INSERT INTO whatsapp_configs (enterprise_id, access_token, whatsapp_business_id)
        VALUES (:eid, :token, :bid)
        ON CONFLICT (enterprise_id) DO UPDATE 
        SET access_token = :token, whatsapp_business_id = :bid, created_at = CURRENT_TIMESTAMP
    """)
    session.execute(query, {"eid": enterprise_id, "token": access_token, "bid": business_id})
    session.commit()
    session.close()

def create_user(email: str, password_hash: str, enterprise_id: int = None, role: str = 'admin'):
    """Créer un utilisateur (Dashboard)."""
    session = SessionLocal()
    query = text("""
        INSERT INTO users (enterprise_id, email, password_hash, role)
        VALUES (:eid, :email, :pass, :role)
        RETURNING id
    """)
    user_id = session.execute(query, {
        "eid": enterprise_id,
        "email": email,
        "pass": password_hash,
        "role": role
    }).scalar()
    session.commit()
    session.close()
    return user_id

def get_user_by_email(email: str):
    """Récupérer un utilisateur par son email."""
    session = SessionLocal()
    query = text("SELECT * FROM users WHERE email = :email")
    result = session.execute(query, {"email": email}).fetchone()
    session.close()
    return dict(result._mapping) if result else None





from sqlalchemy import text
from agentWhatsapp.db.connexion import SessionLocal

def get_product_by_id(product_id: int):
    session = SessionLocal()
    query = text("""
        SELECT * FROM products
        WHERE id = :id AND is_active = true
    """)
    result = session.execute(query, {"id": product_id}).fetchone()
    session.close()

    return dict(result._mapping) if result else None

def get_product_by_name(name: str):
    session = SessionLocal()
    query = text("""
        SELECT * FROM products
        WHERE LOWER(name) LIKE LOWER(:name)
        AND is_active = true
    """)
    result = session.execute(query, {"name": f"%{name}%"}).fetchone()
    session.close()

    return dict(result._mapping) if result else None

def get_all_products():
    session = SessionLocal()
    query = text("SELECT * FROM products WHERE is_active = true")
    results = session.execute(query).fetchall()
    session.close()

    return [dict(row._mapping) for row in results]


from datetime import datetime

def add_client(name: str, phone: str, email: str = None):
    session = SessionLocal()
    query = text("""
        INSERT INTO clients (name, phone, email, status, created_at)
        VALUES (:name, :phone, :email, 'new', :created_at)
        RETURNING id
    """)
    client_id = session.execute(query, {
        "name": name,
        "phone": phone,
        "email": email,
        "created_at": datetime.utcnow()
    }).scalar()

    session.commit()
    session.close()
    return client_id

def get_client_by_phone(phone: str):
    session = SessionLocal()
    query = text("""
        SELECT * FROM clients
        WHERE phone = :phone
    """)
    result = session.execute(query, {"phone": phone}).fetchone()
    session.close()

    return dict(result._mapping) if result else None

def update_client_status(client_id: int, status: str):
    session = SessionLocal()
    query = text("""
        UPDATE clients
        SET status = :status
        WHERE id = :id
    """)
    session.execute(query, {
        "status": status,
        "id": client_id
    })
    session.commit()
    session.close()

def log_conversation(client_id: int, message: str, sender: str):
    session = SessionLocal()
    query = text("""
        INSERT INTO conversation_logs (client_id, message, sender)
        VALUES (:client_id, :message, :sender)
    """)
    session.execute(query, {
        "client_id": client_id,
        "message": message,
        "sender": sender  # client / bot / human
    })
    session.commit()
    session.close()

def get_conversation_history(client_id: int):
    session = SessionLocal()
    query = text("""
        SELECT message, sender, created_at
        FROM conversation_logs
        WHERE client_id = :client_id
        ORDER BY created_at ASC
    """)
    results = session.execute(query, {"client_id": client_id}).fetchall()
    session.close()

    return [dict(row._mapping) for row in results]


#test des fonctions
#print(get_all_products())




"""
Point d'entrée principal de l'application FastAPI pour le webhook WhatsApp.

Pour démarrer le serveur:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from agentWhatsapp.conroller.RabbitMQ import publish_message
from agentWhatsapp.db.tools import (
    get_dashboard_stats, 
    get_recent_customers, 
    get_upcoming_appointments,
    get_all_products,
    create_enterprise,
    list_enterprises,
    upsert_whatsapp_config,
    create_user,
    get_user_by_email
)
from agentWhatsapp.services.auth_service import (
    verify_password, 
    create_access_token, 
    get_current_user,
    get_password_hash
)
from fastapi.security import OAuth2PasswordRequestForm
import logging

app = FastAPI(
    title="WhatsApp AI Agent API",
    description="API pour gérer les webhooks WhatsApp et le Dashboard SaaS",
    version="1.1.0"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Endpoint de santé de l'API"""
    return {
        "status": "healthy",
        "service": "WhatsApp AI Agent API",
        "version": "1.0.0"
    }


# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.get("/health")
async def health_check():
    """Endpoint de health check"""
    return {"status": "ok"}

# =========================================
# AUTHENTICATION
# =========================================

@app.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user_by_email(form_data.username)
    if not user or not verify_password(form_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(
        data={"sub": user["email"], "enterprise_id": user["enterprise_id"], "role": user["role"]}
    )
    return {"access_token": access_token, "token_type": "bearer"}

# =========================================
# DASHBOARD & ADMIN ENDPOINTS (Secured)
# =========================================

@app.get("/dashboard/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user

@app.get("/dashboard/stats/{enterprise_id}")
async def dashboard_stats(enterprise_id: int, current_user: dict = Depends(get_current_user)):
    # Sécurité: un admin d'entreprise ne peut voir que sa propre entreprise
    if current_user["role"] != "superadmin" and current_user["enterprise_id"] != enterprise_id:
        raise HTTPException(status_code=403, detail="Not authorized for this enterprise")
    try:
        return get_dashboard_stats(enterprise_id)
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dashboard/recent-customers/{enterprise_id}")
async def recent_customers(enterprise_id: int, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "superadmin" and current_user["enterprise_id"] != enterprise_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return get_recent_customers(enterprise_id)

@app.get("/dashboard/upcoming-appointments/{enterprise_id}")
async def upcoming_appointments(enterprise_id: int, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "superadmin" and current_user["enterprise_id"] != enterprise_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return get_upcoming_appointments(enterprise_id)

# --- Configuration WhatsApp (Enterprise Admin) ---

@app.post("/admin/whatsapp-config")
async def update_whatsapp(request: Request, current_user: dict = Depends(get_current_user)):
    data = await request.json()
    eid = data.get("enterprise_id")
    
    if current_user["role"] != "superadmin" and current_user["enterprise_id"] != eid:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    token = data.get("access_token")
    bid = data.get("whatsapp_business_id")
    if not eid or not token:
        raise HTTPException(status_code=400, detail="ID Enterprise and Token required")
    upsert_whatsapp_config(eid, token, bid)
    return {"status": "success", "message": "WhatsApp configuration updated"}

# --- Gestion Enterprise (SuperAdmin) ---

@app.post("/superadmin/enterprises")
async def add_enterprise(request: Request, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "superadmin":
        raise HTTPException(status_code=403, detail="SuperAdmin role required")
    data = await request.json()
    name = data.get("name")
    if not name:
        raise HTTPException(status_code=400, detail="Name required")
    eid = create_enterprise(name)
    return {"status": "success", "enterprise_id": eid}

@app.get("/superadmin/enterprises")
async def list_all_enterprises(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "superadmin":
        raise HTTPException(status_code=403, detail="SuperAdmin role required")
    return list_enterprises()


@app.post("/webhook")
async def whatsapp_webhook(request: Request):
    """
    Webhook pour recevoir les messages WhatsApp.
    
    Expected payload:
    {
        "from": "216XXXXXXXX",
        "message": "Bonjour, je cherche un produit",
        "phone_entreprise": "216YYYYYYYY"
    }
    """
    try:
        data = await request.json()
        logger.info(f"Message reçu: {data}")
        
        # Validation des données
        phone_client = data.get("from")
        message = data.get("message")
        enterprise_phone = data.get("phone_entreprise")
        
        if not phone_client:
            raise HTTPException(status_code=400, detail="Champ 'from' manquant")
        
        if not message:
            raise HTTPException(status_code=400, detail="Champ 'message' manquant")
        
        if not enterprise_phone:
            raise HTTPException(status_code=400, detail="Champ 'phone_entreprise' manquant")
        
        # Publier le message dans RabbitMQ
        try:
            publish_message(phone_client, message, enterprise_phone)
            logger.info(f"Message publié dans RabbitMQ pour {phone_client}")
            return {
                "status": "queued",
                "message": "Message en cours de traitement"
            }
        except ValueError as e:
            logger.error(f"Erreur de validation: {e}")
            raise HTTPException(status_code=404, detail=str(e))
        except Exception as e:
            logger.error(f"Erreur lors de la publication: {e}")
            raise HTTPException(status_code=500, detail="Erreur interne du serveur")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur inattendue: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur: {str(e)}")


@app.post("/webhook/test")
async def test_webhook(request: Request):
    """
    Endpoint de test pour le webhook (sans publier dans RabbitMQ)
    """
    try:
        data = await request.json()
        return {
            "status": "test_ok",
            "received_data": data,
            "message": "Test webhook réussi"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erreur: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

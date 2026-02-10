import json
from fastapi import FastAPI, Request
from agentWhatsapp.services.WhatsAppService import WhatsAppService
from .RabbitMQ import publish_message  # notre fonction corrigée

app = FastAPI()
# Pas besoin d'init WhatsAppService ici, on le fait dans le worker

@app.post("/webhook")
async def whatsapp_webhook(req: Request):
    data = await req.json()
    phone_client = data["from"]  # numéro du client
    message = data["message"]    # message envoyé
    enterprise_phone = data.get("phone_entreprise")  # numéro WhatsApp de l'entreprise

    if not enterprise_phone:
        return {"status": "error", "message": "Phone entreprise missing"}

    # Push message in RabbitMQ
    try:
        publish_message(phone_client, message, enterprise_phone)
        return {"status": "queued"}
    except ValueError as e:
        return {"status": "error", "message": str(e)}

# worker.py
from agentWhatsapp.services.WhatsAppService import WhatsAppService
from agentWhatsapp.services.sendWhatsappMessage import send_whatsapp_message  # ta fonction d'envoi

whatsapp_service = WhatsAppService(enterprise_id=1)

def process_message(phone: str, message: str, name: str = None, email: str = None):
    """Fonction qui sera exécutée par le worker RQ."""
    import asyncio
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    reply = loop.run_until_complete(
        whatsapp_service.handle_message(phone=phone, message=message, name=name, email=email)
    )

    # Envoie la réponse au client
    send_whatsapp_message(phone=phone, message=reply)

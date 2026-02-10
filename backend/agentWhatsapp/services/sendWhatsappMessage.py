import requests
from agentWhatsapp.db.tools import get_whatsapp_config, get_whatsapp_number_details

def send_whatsapp_message(enterprise_id: int, to_phone: str, message: str, from_phone: str):
    """
    Envoie un message WhatsApp en utilisant le token et le phone_id spécifiques à l'entreprise.
    """
    # 1. Récupérer le token de l'entreprise
    config = get_whatsapp_config(enterprise_id)
    if not config:
        print(f"Erreur: Configuration WhatsApp manquante pour l'entreprise {enterprise_id}")
        return None
        
    # 2. Récupérer l'ID du numéro envoyeur
    number_details = get_whatsapp_number_details(from_phone)
    if not number_details:
        print(f"Erreur: Détails du numéro {from_phone} introuvables")
        return None
        
    whatsapp_token = config['access_token']
    whatsapp_phone_id = number_details['phone_number_id']
        
    url = f"https://graph.facebook.com/v17.0/{whatsapp_phone_id}/messages"
    headers = {
        "Authorization": f"Bearer {whatsapp_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to_phone,
        "type": "text",
        "text": {"body": message}
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        return response.json()
    except Exception as e:
        print(f"Erreur lors de l'envoi WhatsApp: {e}")
        return None

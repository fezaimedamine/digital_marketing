import json
import pika
from .WhatsAppService import WhatsAppService
from .sendWhatsappMessage import send_whatsapp_message
import asyncio

RABBITMQ_HOST = "localhost"
RABBITMQ_QUEUE = "whatsapp_messages"
RABBITMQ_USER = "admin"
RABBITMQ_PASS = "admin123"

def callback(ch, method, properties, body):
    """
    Callback pour traiter les messages RabbitMQ
    """
    try:
        data = json.loads(body)
        phone_client = data.get("phone_client")
        message = data.get("message")
        enterprise_id = data.get("enterprise_id")
        phone_entreprise = data.get("phone_entreprise")

        if not all([phone_client, message, enterprise_id, phone_entreprise]):
            print("Données manquantes dans le message")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            return

        # Crée l'agent pour cette entreprise
        whatsapp_service = WhatsAppService(enterprise_id=enterprise_id)

        # Crée un nouveau event loop pour gérer l'appel asynchrone
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            bot_reply = loop.run_until_complete(
                whatsapp_service.handle_message(phone_client, message)
            )
            print(f"Réponse bot: {bot_reply}")
            
            # Envoi du message au client via WhatsApp Cloud API
            send_whatsapp_message(
                enterprise_id=enterprise_id,
                to_phone=phone_client,
                message=bot_reply,
                from_phone=phone_entreprise
            )
            
            # Acknowledge le message après traitement réussi
            ch.basic_ack(delivery_tag=method.delivery_tag)
        finally:
            loop.close()
            
    except json.JSONDecodeError as e:
        print(f"Erreur de décodage JSON: {e}")
        # Ne pas requeue si le format est invalide
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    except Exception as e:
        print(f"Erreur traitement: {e}")
        # Requeue le message en cas d'erreur
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

def main():
    """
    Point d'entrée principal du worker RabbitMQ
    """
    try:
        # Connexion RabbitMQ
        print(f"Connexion à RabbitMQ sur {RABBITMQ_HOST}...")
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=RABBITMQ_HOST,
                credentials=credentials
            )
        )
        channel = connection.channel()
        
        # Déclare la queue comme durable
        channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)
        
        # Configure le prefetch pour traiter un message à la fois
        channel.basic_qos(prefetch_count=1)
        
        # Configure le consumer
        channel.basic_consume(
            queue=RABBITMQ_QUEUE, 
            on_message_callback=callback,
            auto_ack=False  # Utilise l'acknowledgement manuel
        )

        print("Worker en attente de messages...")
        channel.start_consuming()
        
    except KeyboardInterrupt:
        print("\nArrêt du worker...")
        if 'connection' in locals() and connection.is_open:
            connection.close()
    except Exception as e:
        print(f"Erreur de connexion RabbitMQ: {e}")
        raise

if __name__ == "__main__":
    main()

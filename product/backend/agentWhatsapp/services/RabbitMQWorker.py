import json
import pika
from agentWhatsapp.services.WhatsAppService import WhatsAppService
import asyncio

RABBITMQ_HOST = "localhost"
RABBITMQ_QUEUE = "whatsapp_messages"

def callback(ch, method, properties, body):
    data = json.loads(body)
    phone_client = data["phone_client"]
    message = data["message"]
    enterprise_id = data["enterprise_id"]

    # Crée l'agent pour cette entreprise
    whatsapp_service = WhatsAppService(enterprise_id=enterprise_id)

    try:
        # Appelle handle_message de façon asynchrone
        loop = asyncio.get_event_loop()
        bot_reply = loop.run_until_complete(
            whatsapp_service.handle_message(phone_client, message)
        )
        print(f"Réponse bot: {bot_reply}")

        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        print("Erreur traitement :", e)
        # message sera requeue par RabbitMQ

# Connexion RabbitMQ
connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
channel = connection.channel()
channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)
channel.basic_qos(prefetch_count=1)
channel.basic_consume(queue=RABBITMQ_QUEUE, on_message_callback=callback)

print("Worker en attente de messages...")
channel.start_consuming()

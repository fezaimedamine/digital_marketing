import json
import pika
import dotenv
from agentWhatsapp.db.tools import get_entreprise_id_by_whatsapp_number

dotenv.load_dotenv()

RABBITMQ_HOST = dotenv.get_key(dotenv.find_dotenv(), "RABBITMQ_HOST")
RABBITMQ_QUEUE = dotenv.get_key(dotenv.find_dotenv(), "RABBITMQ_QUEUE")


def publish_message(phone_client, message, enterprise_phone):
    """Push message to RabbitMQ queue"""

    # Récupère enterprise_id depuis la DB
    enterprise_id = get_entreprise_id_by_whatsapp_number(enterprise_phone)
    if not enterprise_id:
        raise ValueError("Enterprise not found for the given WhatsApp number")

    # Connexion RabbitMQ avec authentification
    credentials = pika.PlainCredentials('admin', 'admin123')
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST, credentials=credentials)
    )
    channel = connection.channel()
    channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)

    # Payload
    payload = {
        "phone_client": phone_client,
        "message": message,
        "enterprise_id": enterprise_id,
        "phone_entreprise": enterprise_phone
    }

    # Publier message
    channel.basic_publish(
        exchange='',
        routing_key=RABBITMQ_QUEUE,
        body=json.dumps(payload),
        properties=pika.BasicProperties(delivery_mode=2)  # persistant
    )

    connection.close()

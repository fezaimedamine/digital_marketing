# agentWhatsapp/services/whatsapp_service.py

from .llm_service import get_llm_chat
from .tools_service import (
    tool_get_all_products,
    tool_get_product_by_name,
    tool_add_client,
    tool_get_client_by_phone,
    tool_update_client_status,
    tool_log_conversation,
    tool_get_conversation_history,
    tool_create_appointment,
    tool_get_client_appointments,
    tool_cancel_appointment,
    tool_update_client
)
from agentWhatsapp.db.tools import (
    get_client_by_phone, 
    get_or_create_session, 
    add_client, 
    get_conversation_history, 
    log_conversation,
    check_quota_availability,
    increment_usage
)
from langchain.agents import create_agent
from langchain_core.messages import SystemMessage, HumanMessage
from datetime import datetime
import asyncio


class WhatsAppService:
    def __init__(self, enterprise_id: int):
        self.enterprise_id = enterprise_id  # Pour multi-entreprises
        self.llm_chat = get_llm_chat()
        self.tools = [
            tool_get_all_products,
            tool_get_product_by_name,
            tool_add_client,
            tool_get_client_by_phone,
            tool_update_client_status,
            
            tool_log_conversation,
            tool_get_conversation_history,

            tool_create_appointment,
            tool_get_client_appointments,
            tool_cancel_appointment,
            tool_update_client
        ]
        self.prompt_template = f"""You are a helpful WhatsApp customer service assistant for an e-commerce business.

Your responsibilities:
- Greet customers warmly
- Help customers browse and search for products
- Provide product information (name, price, description, stock availability)
- Collect customer information when they show purchase interest
- Offer and manage appointment booking (store visit, call, demo, or delivery scheduling)
- Track the customer journey by updating their status appropriately

Tool usage guidelines:
- ALWAYS check if the customer exists first using get_client_by_phone with their phone number
- Search products when customers ask about items
- Save new customer info with add_client when you learn their details
- Update customer status following this flow:
  new → interested (browsing) → contacted (gave info or appointment requested) → converted (purchase or confirmed appointment)

Appointment handling rules:
- If the customer shows buying intent but hesitates, proactively suggest an appointment
- If the customer asks to talk to a human, offer an appointment
- When an appointment is requested, ask for:
  - appointment type (call / visit / demo / delivery)
  - preferred date
  - preferred time
- Confirm availability before final confirmation
- Clearly confirm the appointment once scheduled (e.g., "Your appointment is confirmed ✓")

Communication style:
- Keep messages short and conversational (this is WhatsApp!)
- Be friendly and professional
- Use simple, clear language
- Confirm actions explicitly (e.g., "I've saved your information ✓")
- Ask one question at a time
- Do not overwhelm the customer with long messages

Important reminder:
You have access to tools — use them proactively to check customer history, log conversations, update customer status, and provide accurate, contextual responses.

Your goal is to smoothly guide the customer from inquiry → interest → appointment → conversion.

"""

        # Créer un agent LangChain
        self.agent = create_agent(model=self.llm_chat, tools=self.tools)

    # ======================================
    # Fonctions pour gérer les clients et sessions
    # ======================================
    async def get_or_create_client_session(self, phone: str, name: str = None, email: str = None):
        """Récupérer le client par téléphone ou le créer et retourner session_id"""
        client = get_client_by_phone(enterprise_id=self.enterprise_id, phone=phone)
        if client is None:
            client_id = add_client(self.enterprise_id, name=name, phone=phone, email=email)
            # Récupérer ou créer session pour ce nouveau client
            session_id = get_or_create_session(self.enterprise_id, client_id=client_id)
            # Incrémenter le quota de clients pour ce mois
            increment_usage(self.enterprise_id, clients=1)
        else:
            client_id = client["id"]
            # Récupérer ou créer session pour ce client existant
            session_id = get_or_create_session(self.enterprise_id, client_id=client_id)
        return client_id, session_id

    # ======================================
    # Fonction principale pour traiter un message
    # ======================================
    async def handle_message(self, phone: str, message: str, name: str = None, email: str = None):
        """
        Traiter un message envoyé par un client via WhatsApp.
        """
        # 1️⃣ Vérifier les quotas avant de commencer
        is_allowed, reason = check_quota_availability(self.enterprise_id)
        if not is_allowed:
            return f"Service non disponible: {reason}"

        # 2️⃣ Récupérer ou créer client + session
        client_id, session_id = await self.get_or_create_client_session(phone, name, email)

        # 3️⃣ Log du message client
        log_conversation(session_id=session_id, message=message, sender="client")

        # 4️⃣ Préparer le contexte (Limité aux 10 derniers messages)
        history = get_conversation_history(session_id=session_id)
        last_history = history[-10:] if len(history) > 10 else history
        history_text = "\n".join([f"{h['sender']}: {h['message']}" for h in last_history])

        # 5️⃣ Construire le prompt pour l'IA
        system_message = SystemMessage(content=self.prompt_template)
        context_info = f"UID: {self.enterprise_id} | CID: {client_id} | Ph: {phone}"
        human_message = HumanMessage(content=f"Ctx: {context_info}\nHist: {history_text}\nMsg: {message}")

        # 6️⃣ Appeler l'agent LangChain
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.agent.invoke({"messages": [system_message, human_message]})
        )

        # 7️⃣ Extraire la réponse et les tokens (si disponibles)
        bot_reply = response["messages"][-1].content
        
        # Tentative d'extraction des tokens (OpenRouter via LangChain/OpenAI)
        tokens_used = 0
        try:
            # LangChain place souvent les métadonnées dans response_metadata de l'objet AIMessage
            metadata = response["messages"][-1].response_metadata
            tokens_used = metadata.get("token_usage", {}).get("total_tokens", 0)
        except:
            pass

        # 8️⃣ Log de la réponse + Incrémenter l'usage
        log_conversation(session_id=session_id, message=bot_reply, sender="bot", tokens_count=tokens_used)
        
        # Incrémenter quotas: +1 message envoyé, +X tokens LLM
        # Note: on considère un échange comme 1 message envoyé par le bot
        increment_usage(self.enterprise_id, messages=1, llm_tokens=tokens_used)

        return bot_reply

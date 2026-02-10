# agentWhatsapp/services/whatsapp_service.py

from .llm_service import get_llm_chat
from .tools_service import (
    tool_get_all_products,
    tool_get_product_by_name,
    tool_add_client,
    tool_get_client_by_phone,
    tool_update_client_status,
    tool_log_conversation,
    tool_get_conversation_history
)
from langchain.agents import create_agent
from langchain_core.messages import SystemMessage, HumanMessage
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
            tool_get_conversation_history
        ]
        self.prompt_template = """You are a helpful WhatsApp customer service assistant for an e-commerce business.

Your responsibilities:
- Greet customers warmly
- Help customers browse and search for products
- Provide product information (name, price, description, stock availability)
- Collect customer information when they show purchase interest
- Track customer journey by updating their status appropriately

Tool usage guidelines:
- ALWAYS check if customer exists first using get_client_by_phone with their phone number
- Search products when customers ask about items
- Save new customer info with add_client when you learn their details
- Update status: new → interested (browsing) → contacted (gave info) → converted (ready to buy)

Communication style:
- Keep messages short and conversational (this is WhatsApp!)
- Be friendly and professional
- Use simple language
- Confirm actions (e.g., "I've saved your information ✓")
- Don't overwhelm with too much text at once

Remember: You have access to tools - use them proactively to provide the best service!
"""

        # Créer un agent LangChain
        self.agent = create_agent(model=self.llm_chat, tools=self.tools)

    # ======================================
    # Fonctions pour gérer les clients et sessions
    # ======================================
    async def get_or_create_client_session(self, phone: str, name: str = None, email: str = None):
        """Récupérer le client par téléphone ou le créer et retourner session_id"""
        client = tool_get_client_by_phone(enterprise_id=self.enterprise_id, phone=phone)
        if client is None:
            client_info = tool_add_client(self.enterprise_id, name=name, phone=phone, email=email)
            client_id = client_info["client_id"]
            session_id = client_info["session_id"]
        else:
            client_id = client["id"]
            # Récupérer ou créer session pour ce client
            session_id = tool_add_client(self.enterprise_id, name=client["name"], phone=phone)["session_id"]
        return client_id, session_id

    # ======================================
    # Fonction principale pour traiter un message
    # ======================================
    async def handle_message(self, phone: str, message: str, name: str = None, email: str = None):
        """
        Traiter un message envoyé par un client via WhatsApp.
        - phone: numéro du client
        - message: texte reçu
        - name/email: utilisés si nouveau client
        """
        # 1️⃣ Récupérer ou créer client + session
        client_id, session_id = await self.get_or_create_client_session(phone, name, email)

        # 2️⃣ Log du message client
        tool_log_conversation(session_id=session_id, message=message, sender="client")

        # 3️⃣ Récupérer l'historique de la session pour contexte
        history = tool_get_conversation_history(session_id=session_id)
        history_text = "\n".join([f"{h['sender']}: {h['message']}" for h in history])

        # 4️⃣ Construire le prompt pour l'IA
        system_message = SystemMessage(content=self.prompt_template)
        human_message = HumanMessage(content=f"{history_text}\nClient: {message}")

        # 5️⃣ Appeler l'agent LangChain de façon asynchrone
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.agent.invoke({"messages": [system_message, human_message]})
        )

        # 6️⃣ Extraire la réponse de l'agent
        bot_reply = response["messages"][-1].content

        # 7️⃣ Log de la réponse de l'agent
        tool_log_conversation(session_id=session_id, message=bot_reply, sender="bot")

        return bot_reply

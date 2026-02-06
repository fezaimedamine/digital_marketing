
from langgraph.prebuilt import create_react_agent
from langchain.agents import create_agent
from .llm_service import get_llm_chat
from .tools_service import (
    tool_get_all_products,  
    tool_get_product_by_name,
    tool_add_client,
    tool_get_client_by_phone,
    tool_update_client_status
)



class WhatsAppService:
    def __init__(self):
        self.llm_chat = get_llm_chat()
        self.tools = [
            tool_get_all_products,
            tool_get_product_by_name,
            tool_add_client,
            tool_get_client_by_phone,
            tool_update_client_status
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

Remember: You have access to tools - use them proactively to provide the best service!"""

    

    def fetch_all_products(self):
        return tool_get_all_products()

    def fetch_product_by_name(self, name: str):
        return tool_get_product_by_name(name)

    def create_client(self, name: str, phone: str, email: str = None):
        return tool_add_client(name, phone, email)

    def fetch_client_by_phone(self, phone: str):
        return tool_get_client_by_phone(phone)

    def change_client_status(self, client_id: int, status: str):
        return tool_update_client_status(client_id, status)
    
# Example usage:
WhatsAppService=WhatsAppService()
#agentWhatsapp=create_react_agent(llm=WhatsAppService.llm_chat, tools=WhatsAppService.tools)

agentWhatsapp=create_agent(model=WhatsAppService.llm_chat, tools=WhatsAppService.tools)

from langchain_core.messages import SystemMessage, HumanMessage

def handle_customer_message( message: str):
    result = agentWhatsapp.invoke({
        "messages": [
            SystemMessage(content=WhatsAppService.prompt_template),
            HumanMessage(content=message)
        ]
    })
    return result["messages"][-1].content

print(handle_customer_message(message="Hello! I'm looking tool to manage my clients from your products,i m interesting in crm , give me the name of your product"))


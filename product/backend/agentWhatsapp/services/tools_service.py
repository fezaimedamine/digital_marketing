"""
agentWhatsapp.services.tools_service

Tool wrappers for database operations exposed to the LLM and other services.
These wrappers are meant to be used as callable "tools" by the LLM or other parts of the application.
"""

from langchain.tools import tool
from agentWhatsapp.db.tools import (
    get_all_products,
    get_product_by_name,
    add_client,
    get_client_by_phone,
    update_client_status,
    get_or_create_session,
    log_conversation,
    get_conversation_history
)


# =====================================
# PRODUITS
# =====================================
@tool
def tool_get_all_products(enterprise_id: int):
    """Return all active products for a given enterprise."""
    return get_all_products(enterprise_id=enterprise_id)


@tool
def tool_get_product_by_name(enterprise_id: int, name: str):
    """Search for a product by (partial) name within a given enterprise."""
    return get_product_by_name(enterprise_id=enterprise_id, name=name)


# =====================================
# CLIENTS
# =====================================
@tool
def tool_add_client(enterprise_id: int, name: str, phone: str, email: str = None):
    """Create a new client record under a specific enterprise."""
    client_id = add_client(enterprise_id=enterprise_id, name=name, phone=phone, email=email)
    # Automatically create a session for this client
    session_id = get_or_create_session(enterprise_id=enterprise_id, client_id=client_id)
    return {"client_id": client_id, "session_id": session_id}


@tool
def tool_update_client_status(client_id: int, status: str):
    """Update a client's status."""
    update_client_status(client_id, status)
    return {"success": True}


@tool
def tool_get_client_by_phone(enterprise_id: int, phone: str):
    """Retrieve a client record by phone number for a specific enterprise."""
    return get_client_by_phone(enterprise_id=enterprise_id, phone=phone)


# =====================================
# CONVERSATION LOGS
# =====================================
@tool
def tool_log_conversation(session_id: int, message: str, sender: str):
    """Log a message in the conversation logs for a specific session."""
    log_conversation(session_id=session_id, message=message, sender=sender)
    return {"success": True}


@tool
def tool_get_conversation_history(session_id: int):
    """Retrieve full conversation history for a specific session."""
    return get_conversation_history(session_id=session_id)

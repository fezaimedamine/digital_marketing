"""agentWhatsapp.services.tools_service

Tool wrappers for database operations exposed to the LLM and other services.

Each function in this module is a thin wrapper around the corresponding
implementation in `agentWhatsapp.db.tools`. These wrappers are intended to be
used as callable "tools" by the LLM or by other parts of the application.
Docstrings describe purpose, parameters and return values to make them easy to
use programmatically or to include in tool metadata.
"""

from langchain.tools import tool
from agentWhatsapp.db.tools import (
    get_all_products,
    get_product_by_name,
    add_client,
    get_client_by_phone,
    update_client_status
)


@tool
def tool_get_all_products():
    """Return all active products."""
    return get_all_products()


@tool
def tool_get_product_by_name(name: str):
    """Search for a product by (partial) name."""
    return get_product_by_name(name)


@tool
def tool_add_client(name: str, phone: str, email: str = None):
    """Create a new client record."""
    return add_client(name, phone, email)


@tool
def tool_update_client_status(client_id: int, status: str):
    """Update a client's status."""
    update_client_status(client_id, status)
    return {"success": True}


@tool
def tool_get_client_by_phone(phone: str):
    """Retrieve a client record by phone number."""
    return get_client_by_phone(phone)

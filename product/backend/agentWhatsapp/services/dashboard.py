from agentWhatsapp.db.tool_dashboard import (
    count_all_clients,
    count_interested_clients,
    count_converted_clients
)


def get_clients_kpis(db, enterprise_id: int) -> dict:
    total = count_all_clients(db, enterprise_id)
    interested = count_interested_clients(db, enterprise_id)
    converted = count_converted_clients(db, enterprise_id)

    conversion_rate = 0
    if total > 0:
        conversion_rate = round((converted / total) * 100, 2)

    return {
        "total_clients": total,
        "interested_clients": interested,
        "converted_clients": converted,
        "conversion_rate": conversion_rate
    }

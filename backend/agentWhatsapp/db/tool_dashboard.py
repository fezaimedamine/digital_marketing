from sqlalchemy.orm import Session
from sqlalchemy import text


def count_all_clients(db: Session, enterprise_id: int) -> int:
    return db.execute(
        text("""
            SELECT COUNT(*)
            FROM clients
            WHERE enterprise_id = :eid
        """),
        {"eid": enterprise_id}
    ).scalar()


def count_interested_clients(db: Session, enterprise_id: int) -> int:
    return db.execute(
        text("""
            SELECT COUNT(*)
            FROM clients
            WHERE enterprise_id = :eid
              AND status = 'interested'
        """),
        {"eid": enterprise_id}
    ).scalar()


def count_converted_clients(db: Session, enterprise_id: int) -> int:
    return db.execute(
        text("""
            SELECT COUNT(*)
            FROM clients
            WHERE enterprise_id = :eid
              AND status = 'converted'
        """),
        {"eid": enterprise_id}
    ).scalar()

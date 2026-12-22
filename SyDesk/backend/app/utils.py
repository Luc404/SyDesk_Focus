from datetime import datetime, timezone

def utcnow() -> datetime:
    """Data/hora UTC atual sem timezone (compatível com as colunas DateTime existentes)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

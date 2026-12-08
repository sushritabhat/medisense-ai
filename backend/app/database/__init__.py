from app.database.connection import get_database, close_connection

def get_client():
    """Stub — no client object in local JSON store mode."""
    return None

__all__ = ["get_database", "get_client", "close_connection"]

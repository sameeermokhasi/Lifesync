"""
LifeSync — Security Module (stub for MVP)
"""

# JWT auth is not implemented for the MVP.
# This module is a placeholder for future authentication.

def verify_token(token: str) -> dict:
    """Stub: always returns a valid user."""
    return {"user_id": "admin", "role": "admin"}

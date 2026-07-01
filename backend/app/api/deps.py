"""
Shared FastAPI dependencies injected into route handlers.

Centralizing dependencies here keeps endpoints clean and makes testing easier.
"""

from app.core.database import get_db

# Re-export for convenient imports: `from app.api.deps import get_db`
__all__ = ["get_db"]

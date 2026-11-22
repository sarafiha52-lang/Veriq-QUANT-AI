"""
Project Q-Veritas: MongoDB Lifecycle & Beanie Initialization
Manages async Motor client setup, Beanie ODM registration, explicit connection
state tracking ('connected', 'disconnected', 'unavailable'), active ping health checks,
and production fail-closed safety.
"""

from typing import Any, Literal, Optional

from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

# Prevent Beanie's PyMongo 4.14 driver metadata check from triggering Motor's collection __getattr__
if not hasattr(AsyncIOMotorClient, "append_metadata"):
    def _noop_append_metadata(self, *args, **kwargs):
        pass
    AsyncIOMotorClient.append_metadata = _noop_append_metadata

from backend.core.config import settings
from backend.core.logging import get_logger
from backend.models import ALL_DOCUMENT_MODELS

logger = get_logger("database")

DatabaseState = Literal["connected", "disconnected", "unavailable"]

_motor_client: Optional[Any] = None
_db_connected: bool = False
_db_state: DatabaseState = "disconnected"


def is_db_connected() -> bool:
    """Returns True if MongoDB and Beanie ODM are actively initialized."""
    return _db_connected


def get_motor_client() -> Optional[Any]:
    """Returns the active Motor client instance."""
    return _motor_client


def get_database() -> Optional[Any]:
    """Returns the active target Motor database instance."""
    if _motor_client is not None:
        return _motor_client[settings.MONGODB_DB_NAME]
    return None


def get_db_state() -> DatabaseState:
    """Returns explicit DB state: 'connected', 'disconnected', or 'unavailable'."""
    return _db_state


async def ping_db() -> bool:
    """Executes an active admin ping command against the Motor client to verify live connectivity."""
    global _db_connected, _db_state
    if _motor_client is None:
        if not settings.MONGODB_URI.strip():
            _db_connected = False
            _db_state = "disconnected"
        else:
            _db_connected = False
            _db_state = "unavailable"
        return False
    try:
        await _motor_client.admin.command("ping")
        _db_connected = True
        _db_state = "connected"
        return True
    except Exception as exc:
        logger.warning(f"Live database ping failed: {exc}")
        _db_connected = False
        _db_state = "unavailable"
        return False


async def init_db(client: Optional[Any] = None) -> bool:
    """
    Initialize Motor client and Beanie ODM.
    - In production, a missing or unreachable MongoDB instance raises RuntimeError (fail closed).
    - In development/staging/test, empty MONGODB_URI enters 'disconnected' stateless mode,
      and unreachable MongoDB enters 'unavailable' mode.
    """
    global _motor_client, _db_connected, _db_state

    if client is None and not settings.MONGODB_URI.strip():
        if settings.ENVIRONMENT == "production":
            _db_state = "unavailable"
            _db_connected = False
            raise RuntimeError("MONGODB_URI is required in production.")
        logger.info("MONGODB_URI is not set; running in stateless mode ('disconnected').")
        _motor_client = None
        _db_connected = False
        _db_state = "disconnected"
        return False

    try:
        active_client = client or AsyncIOMotorClient(
            settings.MONGODB_URI,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
        )
        await active_client.admin.command("ping")
        database = active_client[settings.MONGODB_DB_NAME]
        await init_beanie(database=database, document_models=ALL_DOCUMENT_MODELS)
        _motor_client = active_client
        _db_connected = True
        _db_state = "connected"
        logger.info(
            f"MongoDB connected and Beanie initialized for database '{settings.MONGODB_DB_NAME}' "
            f"({len(ALL_DOCUMENT_MODELS)} collections)."
        )
        return True
    except Exception as exc:
        _motor_client = None
        _db_connected = False
        _db_state = "unavailable"
        if settings.ENVIRONMENT == "production":
            logger.error(f"Production MongoDB connection failed ({type(exc).__name__}). Aborting startup.")
            raise RuntimeError(f"Production MongoDB connection failed: {type(exc).__name__}") from exc
        logger.warning(
            f"MongoDB unavailable ({type(exc).__name__}); continuing in stateless mode without DB persistence."
        )
        return False


async def close_db() -> None:
    """Cleanly closes the Motor client during FastAPI shutdown."""
    global _motor_client, _db_connected, _db_state
    if _motor_client is not None:
        try:
            close_fn = getattr(_motor_client, "close", None)
            if callable(close_fn):
                close_fn()
        except Exception as exc:
            logger.warning(f"Error closing MongoDB client: {exc}")
    _motor_client = None
    _db_connected = False
    _db_state = "disconnected"

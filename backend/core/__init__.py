"""
Project Q-Veritas: Core Initialization
"""

from .config import settings
from .logging import get_logger
from .hardware import detect_hardware, ExecutionEnvironment
from .exceptions import QVeritasException

__all__ = ["settings", "get_logger", "detect_hardware", "ExecutionEnvironment", "QVeritasException"]

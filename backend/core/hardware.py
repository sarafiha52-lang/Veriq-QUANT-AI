"""
Project Q-Veritas: Hardware Inspection & Execution Environment Abstraction
Audits compute devices (CPU/CUDA) and establishes reproducible execution limits.
"""

from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
from pathlib import Path
import os
import psutil

from .logging import get_logger

logger = get_logger("hardware")


@dataclass
class ExecutionEnvironment:
    device: str
    device_name: str
    cuda_available: bool
    vram_gb: Optional[float]
    cpu_threads: int
    ram_total_gb: float
    ram_available_gb: float
    container_memory_limit_gb: Optional[float] = None
    container_memory_current_gb: Optional[float] = None
    container_memory_available_gb: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _read_container_memory() -> Dict[str, Optional[float]]:
    """Read cgroup v2/v1 memory limits; host psutil metrics are not container limits."""
    candidates = [
        (Path("/sys/fs/cgroup/memory.max"), Path("/sys/fs/cgroup/memory.current")),
        (Path("/sys/fs/cgroup/memory/memory.limit_in_bytes"), Path("/sys/fs/cgroup/memory/memory.usage_in_bytes")),
    ]
    for limit_path, usage_path in candidates:
        try:
            raw_limit = limit_path.read_text().strip()
            raw_usage = usage_path.read_text().strip()
            if raw_limit == "max":
                return {"limit": None, "current": round(int(raw_usage) / (1024 ** 3), 3), "available": None}
            limit_bytes = int(raw_limit)
            usage_bytes = int(raw_usage)
            # cgroup v1 may expose a huge sentinel when no memory cap is set.
            if limit_bytes >= (1 << 60):
                return {"limit": None, "current": round(usage_bytes / (1024 ** 3), 3), "available": None}
            return {
                "limit": round(limit_bytes / (1024 ** 3), 3),
                "current": round(usage_bytes / (1024 ** 3), 3),
                "available": round(max(0, limit_bytes - usage_bytes) / (1024 ** 3), 3),
            }
        except (OSError, ValueError):
            continue
    return {"limit": None, "current": None, "available": None}


def detect_hardware(force_cpu: bool = False) -> ExecutionEnvironment:
    """
    Inspects host workstation hardware and configures device placement.
    CPU execution is the primary reproducible baseline for Project Q-Veritas.
    """
    # System RAM & CPU threads
    mem = psutil.virtual_memory()
    ram_total = round(mem.total / (1024 ** 3), 2)
    ram_avail = round(mem.available / (1024 ** 3), 2)
    cpu_count = os.cpu_count() or 4

    cuda_available = False
    device_str = "cpu"
    device_name = "CPU"
    vram_gb = None

    try:
        import torch

        if torch.cuda.is_available() and not force_cpu:
            cuda_available = True
            device_str = "cuda"
            device_name = torch.cuda.get_device_name(0)
            vram_gb = round(
                torch.cuda.get_device_properties(0).total_memory / (1024 ** 3), 2
            )
            logger.info(
                f"GPU compute detected: {device_name} ({vram_gb} GB VRAM). Target device: {device_str}"
            )
        else:
            logger.info(
                f"Configured for CPU execution baseline ({cpu_count} logical threads, {ram_avail} GB RAM free)."
            )
    except ImportError:
        logger.warning(
            "PyTorch not yet installed in active environment. Defaulting to CPU detection."
        )

    container_memory = _read_container_memory()
    env = ExecutionEnvironment(
        device=device_str,
        device_name=device_name,
        cuda_available=cuda_available,
        vram_gb=vram_gb,
        cpu_threads=cpu_count,
        ram_total_gb=ram_total,
        ram_available_gb=ram_avail,
        container_memory_limit_gb=container_memory["limit"],
        container_memory_current_gb=container_memory["current"],
        container_memory_available_gb=container_memory["available"],
    )
    return env

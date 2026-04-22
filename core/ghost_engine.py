"""
Ghost Engine — Shim de Retrocompatibilidade → PHANTOM ENGINE v2.0
=================================================================
Todas as importações antigas continuam a funcionar.
O motor real vive em core/phantom_engine.py.
"""
from core.phantom_engine import (
    PhantomEngine   as GhostEngine,
    HardwareAnalyzer,
    HardwareResonator,
    phantom_generate as ghost_generate,
)

__all__ = ["GhostEngine", "HardwareAnalyzer", "HardwareResonator", "ghost_generate"]

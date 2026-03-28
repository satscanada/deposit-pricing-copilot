"""Shim re-export of ``root_agent`` for readers expecting ``backend/agent.py``.

Canonical: ``adk_agents/deposit_pricing/agent.py``. Run ``adk web`` with ``adk_agents``.
"""

from __future__ import annotations

import sys
from pathlib import Path

_backend = Path(__file__).resolve().parent
if str(_backend) not in sys.path:
    sys.path.insert(0, str(_backend))

from adk_agents.deposit_pricing.agent import root_agent  # noqa: E402

__all__ = ["root_agent"]

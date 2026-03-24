"""Pytest defaults: clear settings cache between tests."""

from __future__ import annotations

import pytest
from app.core.settings import get_settings


@pytest.fixture(autouse=True)
def _clear_settings_cache() -> None:
    """Avoid stale settings between tests when env is patched."""
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()

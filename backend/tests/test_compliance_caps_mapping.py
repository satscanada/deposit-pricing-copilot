"""Caps label ↔ flag helpers."""

from __future__ import annotations

from app.agents.compliance_agent_logic import caps_trace_labels_to_flags


def test_caps_trace_labels_to_flags_round_trip() -> None:
    labels = ["MAX_SPREAD_CAP", "PRODUCT_CAP"]
    flags = caps_trace_labels_to_flags(labels)
    assert flags["max_spread_applied"] is True
    assert flags["segment_cap_applied"] is False
    assert flags["product_cap_applied"] is True

"""Tests for calculate-risk skill."""

import json
import pytest
from skills.calculate_risk.skill import calculate_risk, format_output


def test_calculate_risk_success():
    """Test successful risk calculation."""
    result = calculate_risk(
        capital=10000,
        entry_price=100,
        stop_loss=98,
        risk_per_trade=0.005
    )

    assert result["position_size"] == 25
    assert result["risk_amount"] == 50
    assert result["risk_pct"] == 0.5
    assert result["price_risk"] == 2.0


def test_calculate_risk_zero_risk():
    """Test risk calculation with entry_price == stop_loss."""
    result = calculate_risk(
        capital=10000,
        entry_price=100,
        stop_loss=100
    )

    assert result["position_size"] == 0
    assert result["risk_amount"] == 0


def test_format_output():
    """Test output formatting."""
    risk_data = {
        "capital": 10000,
        "entry_price": 100,
        "stop_loss": 98,
        "risk_per_trade_target": 0.02,
        "position_size": 100,
        "risk_amount": 200,
        "risk_pct": 2.0,
        "price_risk": 2.0
    }

    output = format_output(risk_data)
    
    assert "Risk Calculation Results" in output
    assert "$10,000.00" in output
    assert "2.0%" in output
    assert "100 units" in output
    assert "$200.00" in output

"""Tests for monitor-workspace skill."""

import json
import pytest
from skills.monitor_workspace.skill import monitor_workspace, format_output


@pytest.fixture
def mock_watchlist():
    """Mock watchlist JSON."""
    return json.dumps([
        {"symbol": "AAPL"},
        {"symbol": "TSLA"},
        {"symbol": "NQ=F"}
    ])


@pytest.fixture
def mock_chart_data_map():
    """Mock chart data map."""
    # AAPL has a FVG
    aapl_bars = [
        {'timestamp': '2024-01-01T10:00:00', 'open': 190, 'high': 192, 'low': 188, 'close': 191, 'volume': 1000},
        {'timestamp': '2024-01-01T11:00:00', 'open': 187, 'high': 189, 'low': 185, 'close': 188, 'volume': 1000}, # Close > Open (per PD)
        {'timestamp': '2024-01-01T12:00:00', 'open': 184, 'high': 186, 'low': 183, 'close': 185, 'volume': 1000},
    ]
    # Prev Low (188) > Next High (186) -> BULLISH FVG
    
    # TSLA has no patterns
    tsla_bars = [
        {'timestamp': '2024-01-01T10:00:00', 'open': 200, 'high': 202, 'low': 198, 'close': 201, 'volume': 1000},
        {'timestamp': '2024-01-01T11:00:00', 'open': 201, 'high': 203, 'low': 199, 'close': 202, 'volume': 1000},
        {'timestamp': '2024-01-01T12:00:00', 'open': 202, 'high': 204, 'low': 200, 'close': 203, 'volume': 1000},
    ]
    
    return {
        "AAPL": json.dumps({"symbol": "AAPL", "bars": aapl_bars}),
        "TSLA": json.dumps({"symbol": "TSLA", "bars": tsla_bars}),
        "NQ=F": json.dumps({"symbol": "NQ=F", "bars": []}) # Empty
    }


def test_monitor_workspace_success(mock_watchlist, mock_chart_data_map):
    """Test successful workspace monitoring."""
    result = monitor_workspace(
        symbols_json=mock_watchlist,
        chart_data_map=mock_chart_data_map,
        capital=10000.0
    )
    
    assert result["symbols_scanned"] == 3
    assert result["opportunities_found"] >= 1
    assert result["top_opportunities"][0]["symbol"] == "AAPL"


def test_monitor_workspace_empty():
    """Test monitoring with empty watchlist."""
    result = monitor_workspace(symbols_json="[]", chart_data_map={})
    assert "error" in result or result["symbols_scanned"] == 0


def test_format_output_success():
    """Test formatting of monitoring results."""
    results = {
        "symbols_scanned": 10,
        "opportunities_found": 2,
        "top_opportunities": [
            {
                "symbol": "NQ=F",
                "type": "Fair Value Gap",
                "direction": "BULLISH",
                "confluence_score": 8.0,
                "confluence_factors": ["RSI oversold"]
            },
            {
                "symbol": "ES=F",
                "type": "Order Block",
                "direction": "BEARISH",
                "confluence_score": 6.5,
                "confluence_factors": []
            }
        ]
    }
    
    output = format_output(results)
    assert "Workspace Monitor - 10 symbols scanned" in output
    assert "Found 2 total opportunities" in output
    assert "NQ=F" in output
    assert "Score: 8.0/10" in output

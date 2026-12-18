"""Tests for DataUtils.get_price_data functionality."""

import os
import sys
import pandas as pd
import pytest
from unittest.mock import patch, MagicMock

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from src.utils.data_utils import DataUtils

@pytest.fixture
def data_utils():
    """Fixture for DataUtils instance."""
    return DataUtils()

@patch('yfinance.download')
def test_get_price_data_success(mock_download, data_utils):
    """Test successful price data fetching."""
    # Create mock DataFrame
    dates = pd.date_range(start="2023-01-01", periods=5, freq="1h")
    mock_df = pd.DataFrame(
        {
            "Open": [100.0] * 5,
            "High": [105.0] * 5,
            "Low": [95.0] * 5,
            "Close": [102.0] * 5,
            "Volume": [1000] * 5,
        },
        index=dates,
    )
    mock_download.return_value = mock_df

    symbol = "SUCCESS_SYMBOL"
    df = data_utils.get_price_data(symbol, period="1d", interval="1h")

    assert not df.empty
    assert len(df) == 5
    assert "Close" in df.columns
    mock_download.assert_called_once_with(symbol, period="1d", interval="1h", progress=False)

@patch('yfinance.download')
def test_get_price_data_empty(mock_download, data_utils):
    """Test handling of empty data from yfinance."""
    mock_download.return_value = pd.DataFrame()

    df = data_utils.get_price_data("INVALID", period="1d", interval="1h")

    assert df.empty
    mock_download.assert_called_once()

@patch('yfinance.download')
def test_get_price_data_exception(mock_download, data_utils):
    """Test handling of exceptions during data fetching."""
    mock_download.side_effect = Exception("API Error")

    # Use a different symbol to ensure we don't hit the cache
    df = data_utils.get_price_data("UNIQUE_SYMBOL", period="1d", interval="1h")

    assert df.empty
    mock_download.assert_called_once()

@patch('yfinance.download')
def test_get_price_data_multiindex(mock_download, data_utils):
    """Test flattening of MultiIndex columns."""
    # Create mock MultiIndex DataFrame
    dates = pd.date_range(start="2023-01-01", periods=2, freq="1h")
    columns = pd.MultiIndex.from_tuples(
        [("Open", "NQ=F"), ("High", "NQ=F"), ("Low", "NQ=F"), ("Close", "NQ=F"), ("Volume", "NQ=F")],
        names=["Price", "Ticker"]
    )
    mock_df = pd.DataFrame(
        [[100, 105, 95, 102, 1000], [101, 106, 96, 103, 1100]],
        index=dates,
        columns=columns
    )
    mock_download.return_value = mock_df

    df = data_utils.get_price_data("MULTIINDEX_SYMBOL", period="1d", interval="1h")

    assert not isinstance(df.columns, pd.MultiIndex)
    assert df.columns.tolist() == ["Open", "High", "Low", "Close", "Volume"]
    assert len(df) == 2

@patch('yfinance.download')
def test_get_historical_data_success(mock_download, data_utils):
    """Test successful historical data fetching."""
    # Create mock DataFrame
    dates = pd.date_range(start="2023-01-01", periods=10, freq="1d")
    mock_df = pd.DataFrame(
        {
            "Open": [100.0] * 10,
            "High": [105.0] * 10,
            "Low": [95.0] * 10,
            "Close": [102.0] * 10,
            "Volume": [1000] * 10,
        },
        index=dates,
    )
    mock_download.return_value = mock_df

    symbol = "HIST_SYMBOL"
    start = "2023-01-01"
    end = "2023-01-10"
    df = data_utils.get_historical_data(symbol, start, end, interval="1d")

    assert not df.empty
    assert len(df) == 10
    mock_download.assert_called_once_with(symbol, start=start, end=end, interval="1d", progress=False)

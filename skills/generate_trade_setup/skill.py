#!/usr/bin/env python3
"""Generate trade setup skill implementation."""

import sys
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from ict_agent import ICTTradingAgent
from pattern_detector import PatternDetector
from risk_manager import RiskManager
from utils.config_loader import ConfigLoader
from utils.mcp_client import MCPClient
from utils.confluence_analyzer import ConfluenceAnalyzer


def generate_setup(
    chart_data_json: str,
    indicators_json: Optional[str] = None,
    drawings_json: Optional[str] = None,
    capital: float = 10000.0
) -> Dict[str, Any]:
    """
    Generate a complete trade setup based on ICT patterns and confluence factors.

    Args:
        chart_data_json: JSON string from get_active_chart MCP tool
        indicators_json: JSON string from get_indicators MCP tool
        drawings_json: JSON string from get_drawings MCP tool
        capital: Available trading capital

    Returns:
        Dictionary with trade setup details
    """
    try:
        # 1. Parse Data
        df = MCPClient.parse_chart_data(chart_data_json)
        if df.empty:
            return {"error": "No chart data available"}

        indicators = MCPClient.parse_indicators(indicators_json) if indicators_json else {}
        drawings = MCPClient.parse_drawings(drawings_json) if drawings_json else []
        symbol = json.loads(chart_data_json).get("symbol", "Unknown")

        # 2. Load Config
        loader = ConfigLoader()
        try:
            config = loader.load('trading_config.yaml')
        except FileNotFoundError:
            config = {}

        # 3. Detect Patterns
        detector = PatternDetector(config.get('patterns', {}))
        fvgs = detector.detect_fair_value_gaps(df, drawings=drawings)
        order_blocks = detector.detect_order_blocks(df)
        
        all_patterns = fvgs + order_blocks
        if not all_patterns:
            return {"symbol": symbol, "setup_found": False, "message": "No clear ICT patterns detected."}

        # 4. Analyze Confluence and Score
        analyzer = ConfluenceAnalyzer()
        analyzed_patterns = analyzer.analyze(all_patterns, indicators, drawings)
        
        if not analyzed_patterns:
            return {"symbol": symbol, "setup_found": False, "message": "No clear ICT patterns detected."}

        # The analyze method sorts by score descending, so the first one is the best
        best_setup = analyzed_patterns[0]

        # 5. Risk Management
        risk_manager = RiskManager(config=config.get('risk', {}))
        
        entry_price = best_setup.get("entry_price")
        stop_loss = best_setup.get("stop_loss")
        take_profit = best_setup.get("take_profit")
        
        # If pattern doesn't specify levels, calculate them
        if not entry_price or not stop_loss:
            # Fallback to current close or pattern mid-point
            entry_price = df.iloc[-1]['Close']
            # Simplified fallback SL/TP
            stop_loss = entry_price * 0.995 if best_setup.get("direction") == "BULLISH" else entry_price * 1.005
            take_profit = entry_price * 1.015 if best_setup.get("direction") == "BULLISH" else entry_price * 0.985

        position_size = risk_manager.calculate_position_size(
            capital=capital,
            entry_price=entry_price,
            stop_loss=stop_loss
        )

        result = {
            "symbol": symbol,
            "setup_found": True,
            "pattern_type": best_setup["type"],
            "direction": best_setup["direction"],
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "position_size": position_size,
            "risk_amount": position_size * abs(entry_price - stop_loss),
            "confluence_score": best_setup["confluence_score"],
            "confluence_factors": best_setup["confluence_factors"],
            "rr_ratio": abs(take_profit - entry_price) / abs(entry_price - stop_loss) if abs(entry_price - stop_loss) > 0 else 0
        }

        return result

    except Exception as e:
        return {"error": str(e)}


def format_output(setup: Dict[str, Any]) -> str:
    """Format trade setup for user-friendly output."""
    if "error" in setup:
        return f"❌ Error: {setup['error']}"

    if not setup.get("setup_found"):
        return f"ℹ️ No high-probability trade setups found for {setup['symbol']} at this time."

    output = []
    output.append(f"\n🎯 ICT Trade Setup: {setup['symbol']} ({setup['direction']})")
    output.append("=" * 40)
    output.append(f"🧩 Pattern: {setup['pattern_type']}")
    output.append(f"⭐ Confluence Score: {setup['confluence_score']:.1f}/10")
    
    if setup['confluence_factors']:
        output.append("🔍 Factors:")
        for factor in setup['confluence_factors']:
            output.append(f"  • {factor}")
    
    output.append("-" * 40)
    output.append(f"📥 Entry: ${setup['entry_price']:,.2f}")
    output.append(f"🛑 Stop Loss: ${setup['stop_loss']:,.2f}")
    output.append(f"💰 Take Profit: ${setup['take_profit']:,.2f}")
    output.append(f"⚖️ Risk/Reward: 1:{setup['rr_ratio']:.1f}")
    output.append("-" * 40)
    output.append(f"📏 Position Size: {setup['position_size']} units")
    output.append(f"🔥 Potential Risk: ${setup['risk_amount']:,.2f}")
    output.append("=" * 40)

    return "\n".join(output)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python skill.py '<params_json>'")
        sys.exit(1)

    try:
        params = json.loads(sys.argv[1])
        
        result = generate_setup(
            chart_data_json=params.get("chart_data", "{}"),
            indicators_json=params.get("indicators"),
            drawings_json=params.get("drawings"),
            capital=float(params.get("capital", 10000.0))
        )

        print(format_output(result))
        print("\n---JSON---")
        print(json.dumps(result, indent=2))

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)

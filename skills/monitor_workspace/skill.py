#!/usr/bin/env python3
"""Monitor workspace skill implementation."""

import sys
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from pattern_detector import PatternDetector
from utils.config_loader import ConfigLoader
from utils.mcp_client import MCPClient
from utils.confluence_analyzer import ConfluenceAnalyzer


def monitor_workspace(
    symbols_json: str,
    chart_data_map: Dict[str, str],
    capital: float = 10000.0
) -> Dict[str, Any]:
    """
    Monitor multiple symbols for ICT patterns and prioritize setups.

    Args:
        symbols_json: JSON string with watchlist symbols
        chart_data_map: Mapping of symbol to chart data JSON
        capital: Available capital for risk calculation

    Returns:
        Dictionary with monitoring results
    """
    try:
        # 1. Parse watchlist
        symbols = MCPClient.parse_watchlist(symbols_json)
        if not symbols:
            return {"error": "No symbols found in watchlist."}

        # 2. Load Config
        loader = ConfigLoader()
        try:
            config = loader.load('trading_config.yaml')
        except FileNotFoundError:
            config = {}

        detector = PatternDetector(config.get('patterns', {}))
        analyzer = ConfluenceAnalyzer()
        
        all_opportunities = []

        # 3. Scan each symbol
        for symbol in symbols:
            chart_json = chart_data_map.get(symbol)
            if not chart_json:
                continue

            df = MCPClient.parse_chart_data(chart_json)
            if df.empty:
                continue

            # Detect patterns
            fvgs = detector.detect_fair_value_gaps(df)
            order_blocks = detector.detect_order_blocks(df)
            patterns = fvgs + order_blocks

            if not patterns:
                continue

            # Analyze confluence
            analyzed = analyzer.analyze(patterns, {}, []) # No indicators/drawings for scan
            
            for p in analyzed:
                all_opportunities.append({
                    "symbol": symbol,
                    **p
                })

        # 4. Sort and prioritize
        all_opportunities.sort(key=lambda x: x["confluence_score"], reverse=True)

        result = {
            "symbols_scanned": len(symbols),
            "opportunities_found": len(all_opportunities),
            "top_opportunities": all_opportunities[:5] # Top 5
        }

        return result

    except Exception as e:
        return {"error": str(e)}


def format_output(results: Dict[str, Any]) -> str:
    """Format monitoring results for user-friendly output."""
    if "error" in results:
        return f"❌ Error: {results['error']}"

    output = []
    output.append(f"\n📡 Workspace Monitor - {results['symbols_scanned']} symbols scanned")
    output.append("=" * 50)

    if results['opportunities_found'] == 0:
        output.append("No clear ICT patterns found in any of your watchlist symbols.")
    else:
        output.append(f"Found {results['opportunities_found']} total opportunities. Here are the top picks:\n")
        
        for i, opp in enumerate(results['top_opportunities'], 1):
            direction_emoji = "🟢" if opp['direction'] == "BULLISH" else "🔴"
            output.append(
                f"{i}. {direction_emoji} {opp['symbol']} - {opp['type']} "
                f"(Score: {opp['confluence_score']:.1f}/10)"
            )
            output.append(f"   Score details: {', '.join(opp['confluence_factors']) or 'Base pattern strength'}")
            output.append("-" * 30)

    output.append("=" * 50)
    return "\n".join(output)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python skill.py '<params_json>'")
        sys.exit(1)

    try:
        params = json.loads(sys.argv[1])
        
        result = monitor_workspace(
            symbols_json=params.get("watchlist", "[]"),
            chart_data_map=params.get("chart_data", {}),
            capital=float(params.get("capital", 10000.0))
        )

        print(format_output(result))
        print("\n---JSON---")
        print(json.dumps(result, indent=2))

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)

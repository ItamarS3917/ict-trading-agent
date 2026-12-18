#!/usr/bin/env python3
"""Calculate risk skill implementation."""

import sys
import json
from pathlib import Path
from typing import Any, Dict, Optional

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from risk_manager import RiskManager
from utils.config_loader import ConfigLoader


def calculate_risk(
    capital: float,
    entry_price: float,
    stop_loss: float,
    risk_per_trade: Optional[float] = None
) -> Dict[str, Any]:
    """
    Calculate position size and risk metrics.

    Args:
        capital: Available capital
        entry_price: Entry price
        stop_loss: Stop loss price
        risk_per_trade: Risk per trade as decimal (e.g., 0.02 for 2%)

    Returns:
        Dictionary with calculation results
    """
    try:
        # Load configuration
        loader = ConfigLoader()
        try:
            config = loader.load('trading_config.yaml')
        except FileNotFoundError:
            config = {}

        # Initialize RiskManager
        risk_manager = RiskManager(config=config.get('risk', {}))

        # Calculate position size
        position_size = risk_manager.calculate_position_size(
            capital=capital,
            entry_price=entry_price,
            stop_loss=stop_loss,
            risk_per_trade=risk_per_trade
        )

        # Calculate risk/reward
        risk = abs(entry_price - stop_loss)
        risk_amount = position_size * risk
        risk_pct = (risk_amount / capital) * 100 if capital > 0 else 0

        result = {
            "capital": capital,
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "risk_per_trade_target": risk_per_trade or risk_manager.config.get("risk_per_trade", 0.02),
            "position_size": position_size,
            "risk_amount": risk_amount,
            "risk_pct": risk_pct,
            "price_risk": risk
        }

        return result

    except Exception as e:
        return {"error": str(e)}


def format_output(risk_data: Dict[str, Any]) -> str:
    """Format risk calculation results for user-friendly output."""
    if "error" in risk_data:
        return f"❌ Error: {risk_data['error']}"

    output = []
    output.append("\n🛡️ Risk Calculation Results")
    output.append("-" * 30)
    output.append(f"💰 Account Capital: ${risk_data['capital']:,.2f}")
    output.append(f"🎯 Target Risk: {risk_data['risk_per_trade_target']:.1%}")
    output.append(f"📉 Stop Loss: ${risk_data['stop_loss']:,.2f} ({risk_data['price_risk']:,.2f} distance)")
    output.append("-" * 30)
    output.append(f"📏 Optimal Position Size: {risk_data['position_size']} units")
    output.append(f"🔥 Risk Amount: ${risk_data['risk_amount']:,.2f} ({risk_data['risk_pct']:.1f}%)")
    output.append("-" * 30)

    if risk_data['position_size'] == 0:
        output.append("⚠️ Warning: Position size is 0. Distance to stop loss might be too large or capital too small.")

    return "\n".join(output)


if __name__ == "__main__":
    # Expect JSON parameters as first argument
    if len(sys.argv) < 2:
        print("Usage: python skill.py '{\"capital\": 10000, \"entry_price\": 15000, \"stop_loss\": 14950}'")
        sys.exit(1)

    try:
        params = json.loads(sys.argv[1])
        
        # Validate required parameters
        required = ["capital", "entry_price", "stop_loss"]
        missing = [p for p in required if p not in params]
        
        if missing:
            print(f"❌ Error: Missing required parameters: {', '.join(missing)}")
            sys.exit(1)
            
        result = calculate_risk(
            capital=float(params["capital"]),
            entry_price=float(params["entry_price"]),
            stop_loss=float(params["stop_loss"]),
            risk_per_trade=params.get("risk_per_trade")
        )

        # Print formatted output
        print(format_output(result))

        # Also print JSON for Claude to parse
        print("\n---JSON---")
        print(json.dumps(result, indent=2))

    except json.JSONDecodeError:
        print("❌ Error: Invalid JSON input.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)

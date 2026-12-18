import yfinance as yf
import pandas as pd

def test_symbol(symbol):
    print(f"Testing symbol: {symbol}")
    try:
        df = yf.download(symbol, period="1mo", interval="1h", progress=False)
        if df.empty:
            print(f"❌ Result: Empty DataFrame for {symbol}")
        else:
            print(f"✅ Result: Success! {len(df)} bars fetched for {symbol}")
            print(df.tail(2))
    except Exception as e:
        print(f"❌ Result: Error for {symbol}: {e}")

if __name__ == "__main__":
    symbols = ["NQ=F", "MNQ=F", "QQQ"]
    for s in symbols:
        test_symbol(s)
        print("-" * 20)

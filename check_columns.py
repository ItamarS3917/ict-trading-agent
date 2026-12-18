import yfinance as yf
import pandas as pd

df = yf.download("NQ=F", period="1d", interval="1h", progress=False)
print(f"Columns type: {type(df.columns)}")
print(f"Columns: {df.columns.tolist()}")
if isinstance(df.columns, pd.MultiIndex):
    print(f"Level 0: {df.columns.get_level_values(0).tolist()}")
    print(f"Level 1: {df.columns.get_level_values(1).tolist()}")

# Test operations
try:
    print(f"df['High'] type: {type(df['High'])}")
    print(f"df['High'] head:\n{df['High'].head(1)}")
    
    diff = df["High"] >= df["Low"]
    print(f"diff type: {type(diff)}")
    print(f"diff head:\n{diff.head(1)}")
    
    # Try the filtering logic
    df_filtered = df[(df["High"] >= df["Low"])]
    print(f"Filtered len: {len(df_filtered)}")
except Exception as e:
    print(f"❌ Error during operations: {e}")

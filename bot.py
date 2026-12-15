# LIVE BOT - DXY DIVERGENCE - 4 MARKETS - RUN EVERY DAY AT 00:00 GMT
import yfinance as yf
import pandas as pd
from datetime import datetime

print(f"=== LIVE CHECK - {datetime.utcnow().strftime('%Y-%m-%d %H:%M GMT')} ===\n")

# 1 BOT = 1 MARKET - 4 MARKETS
tickers = {
    "XAUUSD": "GC=F",
    "XAGUSD": "SI=F",
    "BTCUSD": "BTC-USD",
    "NAS100": "NQ=F",
}

# Get DXY - last 5 days is enough
dxy = yf.download("DX-Y.NYB", period="5d", interval="1d", progress=False, auto_adjust=True)
if isinstance(dxy.columns, pd.MultiIndex):
    dxy.columns = dxy.columns.get_level_values(0)
dxy_close = dxy['Close']

for symbol, ticker in tickers.items():
    sym = yf.download(ticker, period="5d", interval="1d", progress=False, auto_adjust=True)
    if isinstance(sym.columns, pd.MultiIndex):
        sym.columns = sym.columns.get_level_values(0)

    # Same as backtest - use last closed day
    df = pd.DataFrame({'DXY': dxy_close, 'SYM': sym['Close']}).dropna()
    df['DXY_change'] = df['DXY'].pct_change() * 100
    df['SYM_change'] = df['SYM'].pct_change() * 100

    last = df.iloc[-1]
    dxy_move = float(last['DXY_change'])
    sym_move = float(last['SYM_change'])
    last_close = float(last['SYM'])
    date = df.index[-1].strftime("%Y-%m-%d")

    print(f"--- {symbol} ---")
    print(f"Signal Date: {date} | DXY: {dxy_move:.2f}% | {symbol}: {sym_move:.2f}% | Last Close: {last_close:,.2f}")

    # YOUR 2 RULES - EXACT BOT LOGIC
    if abs(dxy_move) > 0.5 and abs(sym_move) < 0.1:
        if dxy_move > 0:
            direction = "SHORT"
            sl = last_close * (1 + 0.15/100)
            tp = last_close * (1 - 0.30/100)
            reason = "DXY pushed UP, market stayed flat"
        else:
            direction = "LONG"
            sl = last_close * (1 - 0.15/100)
            tp = last_close * (1 + 0.30/100)
            reason = "DXY pushed DOWN, market stayed flat"

        print(f">>> TRADE {symbol} {direction} TODAY <<<")
        print(f"Reason: {reason}")
        print(f"Entry: Market Open Today (use open price)")
        print(f"SL: {sl:,.2f} (+/-0.15%) | TP: {tp:,.2f} (+/-0.30%)")
        print(f"Risk $100 / Reward $200")
    else:
        print(f"NO TRADE - No divergence")
    print("")

print("=== END OF CHECK ===")
print("Run this once per day at 00:00 GMT, before market open.")

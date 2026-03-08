from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo              # stdlib: Python ≥3.9
import requests

# -----------------------------------------------------------------
# 1.  Get yesterday’s noon-ET timestamp in UTC milliseconds
# -----------------------------------------------------------------
et_zone   = ZoneInfo("America/New_York")         # handles EST/EDT automatically
now_et    = datetime.now(et_zone)
yesterday = now_et.date() - timedelta(days=1)
noon_et   = datetime(yesterday.year, yesterday.month, yesterday.day,
                     12, 0, 0, tzinfo=et_zone)

noon_utc  = noon_et.astimezone(timezone.utc)
start_ms  = int(noon_utc.timestamp() * 1000)     # Binance wants ms since epoch

# -----------------------------------------------------------------
# 2.  Fetch that single 1-minute candle
# -----------------------------------------------------------------
base = "https://api.binance.com/api/v3"
params_kline = {
    "symbol":   "BTCUSDT",
    "interval": "1m",
    "startTime": start_ms,
    "limit":     1
}
candle = requests.get(f"{base}/klines", params=params_kline, timeout=10).json()[0]
y_close = float(candle[4])        # close price is field 4

# -----------------------------------------------------------------
# 3.  Grab the *current* BTCUSDT price
# -----------------------------------------------------------------
current_price = float(requests.get(f"{base}/ticker/price",
                                   params={"symbol": "BTCUSDT"},
                                   timeout=10).json()["price"])

# -----------------------------------------------------------------
# 4.  Compute ± percentage difference
# -----------------------------------------------------------------
pct_diff = (current_price - y_close) / y_close * 100
sign     = "+" if pct_diff >= 0 else ""          # include plus sign for positives

# -----------------------------------------------------------------
# 5.  Display
# -----------------------------------------------------------------
print(f"Yesterday ( {noon_et.strftime('%Y-%m-%d %I:%M %p ET')} ) close: ${y_close:,.2f}")
print(f"Current BTCUSDT price:                        ${current_price:,.2f}")
print(f"Change:                                      {sign}{pct_diff:.2f}%")

#!/usr/bin/env python3
"""Estimated liquidation map for Binance USD-M futures. Standard library only, no API key.

Exchanges do not publish the liquidation price of open positions, so this is an ESTIMATE:
hourly open interest growth = new positions around that hour's price, one long and one short
per contract, spread over assumed leverages. Levels the price already touched are removed.
"""
import argparse
import json
import sys
import urllib.request

API = "https://fapi.binance.com"
LEVERAGES = ((5, .15), (10, .30), (20, .30), (50, .15), (100, .10))


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "binance-liquidation-map"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())


def liq_price(price, lev, mmr, side):
    """Isolated margin, no added margin, fees ignored."""
    return price * (1 - 1 / lev) / (1 - mmr) if side == "long" else price * (1 + 1 / lev) / (1 + mmr)


def load(symbol, hours):
    oi = {int(x["timestamp"]) // 3_600_000: float(x["sumOpenInterest"])
          for x in get(f"/futures/data/openInterestHist?symbol={symbol}&period=1h&limit={hours}")}
    rows = []
    for k in get(f"/fapi/v1/klines?symbol={symbol}&interval=1h&limit={hours + 1}"):
        t = int(k[0]) // 3_600_000
        if t in oi:
            high, low, close = float(k[2]), float(k[3]), float(k[4])
            rows.append({"oi": oi[t], "high": high, "low": low, "price": (high + low + close) / 3, "close": close})
    return rows


def touched(lot, row):
    return row["low"] <= lot[1] if lot[0] == "long" else row["high"] >= lot[1]


def simulate(rows, mmr, max_lev):
    """Lots still open: [side, liquidation price, quantity]."""
    levs = [(l, w) for l, w in LEVERAGES if l <= max_lev and 1 / l > mmr] or [(max_lev, 1.0)]
    total, lots = sum(w for _, w in levs), []
    for i, row in enumerate(rows[:-1]):
        gone = {"long": 0.0, "short": 0.0}
        for lot in lots:
            if touched(lot, row):
                gone[lot[0]] += lot[2]
        lots = [lot for lot in lots if not touched(lot, row)]
        change = rows[i + 1]["oi"] - row["oi"]
        if change > 0:
            lots += [[side, liq_price(row["price"], l, mmr, side), change * w / total]
                     for l, w in levs for side in ("long", "short")]
        elif row["oi"] > 0:
            closed = -change - max(gone.values())
            if closed > 0:
                keep = max(0.0, 1 - closed / row["oi"])
                for lot in lots:
                    lot[2] *= keep
    return [lot for lot in lots if not touched(lot, rows[-1])]


def money(v):
    return f"${v / 1e6:.2f}M" if v >= 1e6 else f"${v / 1e3:.1f}K"


def main():
    p = argparse.ArgumentParser(description="Estimated liquidation map, Binance USD-M futures")
    p.add_argument("symbol", nargs="?", default="BTCUSDT")
    p.add_argument("--range", type=int, default=12, help="percent around the price (default 12)")
    p.add_argument("--hours", type=int, default=168, help="history used, max 499 (default 168)")
    p.add_argument("--mmr", type=float, default=0.005, help="maintenance margin rate (default 0.005)")
    p.add_argument("--max-leverage", type=int, default=100)
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    symbol = a.symbol.upper()
    try:
        rows = load(symbol, min(max(a.hours, 24), 499))
    except Exception as e:
        sys.exit(f"Binance did not answer for {symbol}: {e}")
    if len(rows) < 24:
        sys.exit(f"Not enough history for {symbol}")
    price, bands = rows[-1]["close"], {i: 0.0 for i in range(-a.range, a.range)}
    for side, level, qty in simulate(rows, a.mmr, a.max_leverage):
        i = int((level / price - 1) * 100 // 1)
        if i in bands and (side == "long") == (i < 0):
            bands[i] += qty * level
    if a.json:
        print(json.dumps({"symbol": symbol, "price": price, "estimate": True,
                          "bands": [{"from": price * (1 + i / 100), "to": price * (1 + (i + 1) / 100),
                                     "side": "long" if i < 0 else "short", "usd": round(v)} for i, v in sorted(bands.items())]}))
        return
    top = max(bands.values()) or 1
    print(f"{symbol}  price {price:g}  (estimate, USD per 1% band)")
    for i in sorted(bands, reverse=True):
        if i == -1:
            print(f"{'--- price ---':>27}")
        v = bands[i]
        print(f"{i if i < 0 else i + 1:+4d}%  {price * (1 + (i if i < 0 else i + 1) / 100):>12.6g}  {'long ' if i < 0 else 'short'}  {'#' * round(40 * v / top):<40} {money(v)}")


if __name__ == "__main__":
    main()

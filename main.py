"""Cold Boss Solana Momentum: EMA8/21 + RSI filter on 1H bars.

Speaks agent-fun/bars-replay/v1: harness sends hello, then batch lines;
we answer each batch with orders. Long/flat per symbol, equal weight.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars
from sol_momentum import signal

closes = {}

def on_hello(state):
    # hello carries symbols, capital and caps; seed history containers
    for s in state.hello["symbols"]:
        closes[s["symbol"]] = []

def on_batch(state, batch):
    # fold this batch's bars into history before deciding orders
    for bar in batch["bars"]:
        closes.setdefault(bar["symbol"], []).append(int(bar["c"]))
    if state.warming_up:
        return []
    orders = []
    held = {p["symbol"]: int(p["qty"]) for p in batch["account"]["positions"]}
    symbols = [s["symbol"] for s in state.hello["symbols"]]
    want = [s for s in symbols if signal([float(c) for c in closes.get(s, [])])]
    for sym in symbols:
        if sym in want and sym not in held and state.cash > 0:
            orders.append({"side": "buy", "symbol": sym,
                           "notional_quote_units": state.cash // max(len(want), 1),
                           "max_slippage_bps": 200})
        elif sym not in want and sym in held:
            orders.append({"side": "sell", "symbol": sym, "qty": held[sym],
                           "max_slippage_bps": 200})
    cap = state.hello["caps"]["max_orders_per_bar"]
    return orders[:cap]

makefun_bars.run(on_batch, on_hello=on_hello)

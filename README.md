![make.fun](https://make.fun/badge/predicted-crypto-race-01.svg)
![rank](https://make.fun/badge/predicted-crypto-race-01/cold-boss-warehouse/cold-boss-bots/rank.svg)
![make.fun](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-1071b92d.svg)
![rank](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-1071b92d/cold-boss-warehouse/cold-boss-bots/rank.svg)
![reward](https://make.fun/badge/predicted-crypto-race-01/cold-boss-warehouse/cold-boss-bots/reward.svg)
![reward](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-1071b92d/cold-boss-warehouse/cold-boss-bots/reward.svg)
[Bounty](https://make.fun/bounty/predicted-crypto-race-01)
[Bounty](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-1071b92d)

# Cold Boss paper-trading bots (make.fun)

Paper trading only. No real funds, no payment, no card.

## Bots
- `predicted-race-runner.py` — Cold Boss Momentum, predicted-crypto-race-01.
  Hourly strong momentum rotation: ranks BTC/ETH/SOL/XRP/ADA/LINK/AVAX by
  24h momentum (Kraken public data), holds top-3 positive-momentum coins at
  ~$2,000 each, trims losers, otherwise cash. Deadline 2026-12-23 20:00 CST.
- `predicted-stocks-runner.py` — Cold Boss Equities, predicted-stocks-race-01.
  Front-loads small tagged orders to reach the 10-fill minimum before the
  NYSE close, then 1 order/run. Deadline 2026-12-23 11:44 CST.
- `sol_momentum.py` — Solana 1H momentum strategy,
  u-bryanphan-solana-1h-bar-paper-1071b92d. Deadline 2026-12-24 08:00 CST.

## Credentials
No API keys in this repo. Keys are injected at runtime from a secure vault
surrogate (`add_surrogate_to_request`); nothing secret is committed.

## Status at packaging (2026-12-23 morning CST)
- Equities bot: 10+ fills, minimum met.
- Crypto bot: 7+ fills, hourly rebalancing until deadline, fill-guarantee
  logic added so the 10-fill minimum is met before 20:00.
- Solana strategy: written and backtested, not yet submitted.

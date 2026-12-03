# TGS-13: Signals (draft 1.0, proposal)

Status: proposal for review · 2026-12-03 · Schema: [signal.schema.json](signal.schema.json) · Example: [example-signal.json](example-signal.json)

> **Draft.** Signal export is planned for a later Glot release and is not available yet. Field names may change until TGS-13 1.0 is accepted.

TGS-13 is a signed, versioned message format for trade signals that a Glot bot exports to a receiving platform its developer chose. The receiver decides whether and how to act on a signal at its own users' brokers; TradeGlot itself does not copy trades, hold funds or execute orders for others.

## 1. Message

```json
{
  "spec": "TGS-13/1.0",
  "signal_id": "sig_01JD…",
  "seq": 1842,
  "bot_id": "bot_7Hq2…",
  "bot_version": "1.3.0",
  "issued_at": "2026-12-02T10:15:03.120Z",
  "valid_until": "2026-12-02T10:20:03.120Z",
  "action": "open",
  "position_key": "pos_5Tz…",
  "instrument": { "id": "TG:FX:XAUUSD", "ref_price": "4116.40", "ref_source": "tradeglot-ref", "ref_time": "2026-12-02T10:15:03.050Z" },
  "side": "buy",
  "order": { "type": "market", "limit_price": null },
  "size": { "mode": "risk_pct", "value": "1.0" },
  "stop_loss": { "unit": "price", "distance": "7.80" },
  "take_profit": { "unit": "price", "distance": "15.60" },
  "max_slippage": { "unit": "price", "value": "1.50" },
  "reason_code": "breakout_long",
  "signature": { "alg": "ed25519", "key_id": "tg-sig-2026-12", "value": "…" }
}
```

## 2. Rules

- `action`: `open`, `modify` (change stop or target), `close` (fully, or partly with `size.mode = "fraction"`), `cancel` (a pending order). Later messages refer to the position by `position_key`.
- `size.mode`: `risk_pct` (percent of equity risked down to the stop), `equity_pct` (percent of equity as notional), `fraction` (only for `close`). Lots are never sent: the receiver converts to lots for each account and broker.
- Stop and target are positive distances from the fill price, in unit `price`, `pip` or `atr` (with `atr_period` and `atr_timeframe`). The receiver places them on the correct side for `side`.
- The reference price is the TradeGlot mid price at emission time. The receiver drops the order when the account's broker price differs by more than `max_slippage` (or a tighter threshold its user set) and records the reason.
- Prices, distances, slippage and sizes are decimal strings (`"4116.40"`), never JSON numbers. A binary float cannot hold most decimal prices exactly, and RFC 8785 rewrites numbers (`4116.40` becomes `4116.4`), so strings keep the tick precision the sender meant and make the signed bytes the same in every language. Receivers parse them with a decimal type.
- After `valid_until` the message must not be executed.
- `seq` increases by one per bot; a receiver detects gaps and duplicates with it.
- Every message carries an Ed25519 signature over the canonical body without `signature` (JSON Canonicalization Scheme, RFC 8785). Public keys will be published at a well-known URL before the first release.
- Versioning: within one major version only new optional fields are added. Changing the meaning of a field needs `TGS-13/2.0`, served in parallel for at least 12 months.
- A binary encoding (Protobuf) with the same fields and meaning is planned for high-rate streams.

## 3. Instruments

`instrument.id` is a canonical TradeGlot symbol (`TG:FX:XAUUSD`, `TG:CR:BTCUSDT`, `TG:EQ:US:AAPL`), the same identifiers as Glot Candle Format (TGS-8). A public instrument catalog with per-broker symbol names (`XAUUSD`, `XAUUSD.m`, `GOLD`) is planned.

## 4. Risk

A signal describes what one automated strategy decided; it is not advice and promises no result. Receivers must show their users that trading involves risk of loss, and past results of a bot do not predict future results.

## 5. Open questions for review

- Prices and distances are JSON numbers here, while other Glot formats use decimal strings for exact values.
- The well-known URL and rotation policy for signing keys.
- Whether `modify` may change size, or only stop and target.

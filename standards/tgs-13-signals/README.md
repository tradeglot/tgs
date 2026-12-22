# TGS-13: Signals

Status: **1.0** · 2026-12 · Schema: [signal.schema.json](signal.schema.json) · Examples: [open](example-signal.json), [modify](example-modify.json), [close](example-close.json) · Signed test vector: [test-vector.json](test-vector.json)

> **What exists today.** The message format is fixed. Signal export from TradeGlot is not open to the public yet, so no live signals are sent and no signing key is published.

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

- `action`: `open`, `modify` (change only the stop or the target; never the size or the order), `close` (fully, or partly with `size.mode = "fraction"`), `cancel` (a pending order). Later messages refer to the position by `position_key`.
- `size.mode`: `risk_pct` (percent of equity risked down to the stop), `equity_pct` (percent of equity as notional), `fraction` (only for `close`). Lots are never sent: the receiver converts to lots for each account and broker.
- `order.type` is `market`, or `limit` with `limit_price`. `limit_price` is `null` or absent for a market order.
- Stop and target are distances from the fill price, in unit `price`, `pip` or `atr` (with `atr_period` and `atr_timeframe`). In `open` they are positive, and the receiver places them on the correct side for `side`. In `modify` the stop distance is still measured from the entry price and may be `"0"` (stop at entry) or negative (stop beyond entry, which keeps part of a gain).
- An `open` always has a stop. `take_profit` is optional; `null` or absent means no target, and in `modify` `null` removes the target while absent leaves it as it is.
- The reference price is the TradeGlot mid price at emission time. The receiver drops the order when the account's broker price differs by more than `max_slippage` (or a tighter threshold its user set) and records the reason.
- Prices, distances, slippage and sizes are decimal strings (`"4116.40"`), never JSON numbers. A binary float cannot hold most decimal prices exactly, and RFC 8785 rewrites numbers (`4116.40` becomes `4116.4`), so strings keep the tick precision the sender meant and make the signed bytes the same in every language. Receivers parse them with a decimal type.
- After `valid_until` the message must not be executed.
- `seq` increases by one per bot; a receiver detects gaps and duplicates with it.
- Every message carries an Ed25519 signature over the canonical body without `signature` (JSON Canonicalization Scheme, RFC 8785). `signature.value` is base64url without padding. [test-vector.json](test-vector.json) holds a signed message, its canonical form and a published test key.
- The sender publishes its public keys as a JSON Web Key Set at `/.well-known/tgs-keys.json` on its identity host (for TradeGlot `https://id.tradeglot.com/.well-known/tgs-keys.json`, which answers 404 until export opens). A receiver picks the key by `kid` = `signature.key_id`. After a rotation the previous key stays listed, so messages already sent still verify; a receiver that meets an unknown `key_id` fetches the set again once, then refuses the message.
- Versioning: within one major version only new optional fields are added. Changing the meaning of a field needs `TGS-13/2.0`, served in parallel for at least 12 months.
- A binary encoding (Protobuf) with the same fields and meaning is planned for high-rate streams.

## 3. Instruments

`instrument.id` is a canonical TradeGlot symbol (`TG:FX:XAUUSD`, `TG:CR:BTCUSDT`, `TG:EQ:US:AAPL`), the same identifiers as Glot Candle Format (TGS-8). A public instrument catalog with per-broker symbol names (`XAUUSD`, `XAUUSD.m`, `GOLD`) is planned.

## 4. Risk

A signal describes what one automated strategy decided; it is not advice and promises no result. Receivers must show their users that trading involves risk of loss, and past results of a bot do not predict future results.

## 5. What a receiver checks

In this order, and it refuses the message at the first failure:

1. The body validates against [signal.schema.json](signal.schema.json).
2. The signature verifies with a key of the sender's set.
3. `valid_until` is not past.
4. `seq` is new for this `bot_id`. A repeated `signal_id` is answered as before and not executed again.
5. The account's price is within `max_slippage` of the reference price.

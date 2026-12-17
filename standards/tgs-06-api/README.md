# TGS-6: API and events (draft 0.1, proposal)

Status: proposal for review · 2026-12-17 · Schemas: [catalog-entry.schema.json](catalog-entry.schema.json), [webhook-event.schema.json](webhook-event.schema.json) · Examples: [example-catalog-entry.json](example-catalog-entry.json), [example-webhook-event.json](example-webhook-event.json)

> **Draft.** TradeGlot's public partner API is not live yet. Field names and event types may change until TGS-6 1.0 is accepted. The local engine interface is the [Glot Engine Protocol](https://github.com/tradeglot/glot-engine-protocol).

This is the one technical rule set for every connection between TradeGlot and a third party: a partner that calls TradeGlot, and a third party TradeGlot calls for a user. It covers four methods (MCP, REST, WebSocket, webhooks), how each one signs in, what data looks like, how events are signed and retried, and the checks a partner passes before it is listed in the catalog users search during setup.

This standard keeps these fixed: TradeGlot holds no customer funds and matches no orders; copy trading happens at copy partners, never inside TradeGlot; an AI agent acts on an account only within the level its owner granted; signals follow [TGS-13](../tgs-13-signals/README.md).

## 1. Who connects

| Kind (`kind`) | Examples | Direction | What TradeGlot uses it for |
| --- | --- | --- | --- |
| `data_source` | Exchange public feeds, MetaTrader feed EAs, data partners | Partner → TradeGlot | Prices and bars |
| `ai_provider` | AI analytics partners | Both | Signals, money-management numbers, research shown with a source label |
| `execution_venue` | Exchanges, brokers, MT5 brokers | TradeGlot → venue, for one user | Read the user's account; draft or send that user's orders within the level the user set |
| `copy_platform` | Copy-trading platforms | Both | Sign-in, signal export (TGS-13); copying itself stays at the partner |
| `alert_source` | Charting-platform alerts | Source → TradeGlot | The user's own alert becomes a draft or a paper order |
| `ai_client` | Any MCP client | Client → TradeGlot | Glot code tools now; account tools under OAuth scopes later |

TradeGlot acts only for the account owner on the owner's accounts. No connection lets anyone follow another person's trades inside TradeGlot.

## 2. Choosing a method

| Method (`type`) | Use it for | Prefer when |
| --- | --- | --- |
| `mcp` | Tools an AI client calls (read, draft, request) | The venue or partner already ships an official MCP server, or the caller is an AI client |
| `rest` | Request and response: accounts, orders, history, catalogs | Always available as the base method |
| `websocket` | Streams: quotes, ticks, order and fill updates | Latency under a second matters |
| `webhook_in` | A third party pushes an event to TradeGlot | The sender cannot hold a session (alerts, partner events) |
| `webhook_out` | TradeGlot pushes an event to a partner | The partner must react to a user or bot event (signal, link, revoke) |
| `ea_bridge` | MetaTrader terminals (for example a read-only feed EA) | The venue has no API for third parties |

A partner may offer several methods. The catalog lists them all; setup offers the fastest safe one first (§9).

### 2.1 The TradeGlot MCP hub

All MCP traffic goes through one endpoint, `mcp.tradeglot.com` (stateless MCP, being built; the code tools are live today at `studio-preview.tradeglot.com/api/mcp` and move there). Tools are grouped by namespace: `glot.*` (code), one namespace per partner (for example `<partner>.*`), and `account.*` and `orders.*` for the user's venues. A user sees only the namespaces they switched on and the scopes their token carries.

A partner joins the hub by registering its own MCP server, its OAuth client and its tool list. TradeGlot reviews every tool before it is listed. Read and analytics tools are passed through under the partner's namespace; **partner tools that write, trade or move money are never passed through**: orders reach a venue only through `orders.*`, after the authority and risk checks in §4.

MetaTrader 5 accounts connect through an EA in the user's own terminal (Windows, Wine on macOS and Linux, or a VPS) that calls out to the hub with a per-terminal key the user can revoke. TradeGlot never asks for an MT5 password and never hosts customers' terminals.

## 3. Sign-in and credentials

Order of preference, best first:

1. **OAuth 2.1** with authorization code and PKCE. TradeGlot is the client when it connects to a venue; TradeGlot ID is the provider when a partner or AI client connects to TradeGlot (`https://auth.tradeglot.com/.well-known/openid-configuration`). Access tokens at most 15 minutes, refresh tokens rotate on every use.
2. **Restricted API key** made by the user at the venue: only the permissions the chosen level needs, withdrawal and transfer permissions off, IP allowlist set to TradeGlot's published egress ranges when the venue supports it.
3. **Partner key with HMAC** for server-to-server partners : key id in a header, HMAC-SHA256 over a canonical string, IP allowlist on the partner side.
4. **Connection token** for EAs and webhook senders that cannot do the above: a random token per connection, shown once, revocable.

Rules for every method:
- Credentials are stored encrypted, never returned by any API, never shown to an AI model, and removed on revoke.
- The user can revoke any connection in one step in the Connections screen; revoking at the venue has the same effect at the next call.
- Passwords are never collected. A venue that offers only username and password sign-in is not listed.

## 4. Scopes and authority levels

TradeGlot scopes: `market:read`, `account:read`, `orders:draft`, `orders:request`, `orders:mandate`. There is no `funds:*` scope and no tool or endpoint that withdraws or transfers money.

| Level | Needs from the venue connection | TradeGlot scope |
| --- | --- | --- |
| A0 Read | Read market data and account | `market:read`, `account:read` |
| A1 Draft | A0 (the user sends the order) | `orders:draft` |
| A2 Approve each order | Trade permission | `orders:request` |
| A3 Mandate | Trade permission; isolated sub-account recommended | `orders:mandate` |

A catalog entry states the highest level its method can support (`max_level`). The level actually used is the lower of that, the user's choice, and the phase rule (Phase 1: A2 and A3 on paper only). Cancelling an order and closing a position the agent opened are always allowed.

## 5. Data rules (all methods)

- Prices, sizes, money, fees and distances are **decimal strings** (`"4116.40"`), never JSON numbers.
- Times are RFC 3339 in UTC with milliseconds (`2026-12-17T08:30:00.120Z`). A source that uses broker server time states its UTC offset in its catalog entry.
- Instruments use TradeGlot ids (`TG:FX:XAUUSD`, `TG:CRYPTO:BTCUSDT`) plus the venue's own symbol.
- Order sizes from TradeGlot bots are `risk_pct` or `equity_pct` (TGS-13); the venue adapter converts to units or lots per account.
- Field names are `snake_case`. Unknown fields are ignored by readers, so additions never break them.

## 6. REST

- HTTPS only, JSON bodies, versioned paths (`/v1/...`).
- Errors use `application/problem+json` (RFC 9457) with a stable `code` (for example `OUTSIDE_MANDATE`, `SCOPE_MISSING`, `RATE_LIMITED`).
- Every request that creates something takes an `Idempotency-Key` header; a repeat with the same key returns the first result for 24 hours.
- Lists use cursor pagination (`?cursor=`, `next_cursor` in the response).
- Rate limits answer `429` with `Retry-After`; clients back off exponentially with jitter.

## 7. WebSocket

- Subscribe with `{"op":"subscribe","channel":"quotes","instruments":["TG:FX:XAUUSD"]}`; the server confirms with `subscribed`.
- Every data message carries `seq` per channel. A gap means the client refills from REST and continues.
- Heartbeat every 30 s each way; no message for 90 s means reconnect.
- A quote older than its stated freshness limit is marked stale, never shown as live.

## 8. Webhooks

Both directions use the envelope in [webhook-event.schema.json](webhook-event.schema.json):

```json
{
  "id": "evt_01JF7Q2M8C6Z",
  "type": "order.filled",
  "spec": "tg-webhook/0.1",
  "created_at": "2026-12-17T08:30:00.120Z",
  "connection_id": "con_5Tz8",
  "seq": 418,
  "data": { }
}
```

Signing (`webhook_out`, and `webhook_in` from partners that can sign): header `TradeGlot-Signature: t=<unix seconds>,v1=<hex HMAC-SHA256(secret, t + "." + raw body)>`. The receiver recomputes over the raw bytes, compares in constant time, and rejects a `t` more than 5 minutes off. Secrets rotate with two valid at once for 24 hours. TGS-13 signals keep their own Ed25519 signature inside `data`.

Delivery: the receiver answers `2xx` within 10 s and does the work afterwards. TradeGlot retries failures with exponential backoff for 24 hours, then marks the endpoint failing and tells the owner. Delivery is at least once and order is not guaranteed: receivers deduplicate by `id` and order by `seq`.

Senders that cannot sign (for example charting-platform alerts that come only from published IP addresses, without a signature): the URL carries a per-connection token, TradeGlot checks the source IP list and an optional passphrase in the body, and the result is at most a draft (A1) or a paper order. Such an alert never sends a real-money order on its own.

Event types in 0.1: `connection.linked`, `connection.revoked`, `order.drafted`, `order.requested`, `order.approved`, `order.rejected`, `order.filled`, `order.cancelled`, `mandate.paused`, `signal.issued` (TGS-13), `alert.received`, `partner.status`.

## 9. Catalog entry and listing

Every third party users can pick during setup has one entry that passes [catalog-entry.schema.json](catalog-entry.schema.json): who it is, its kind, markets, each method with its sign-in, official docs link and what it can do, the highest level, the setup steps a user follows, safety facts (withdrawal off, IP allowlist, sub-account), TradeGlot's adapter state, and the date and source the facts were checked.

Listing stages (`listing`):

| Stage | Meaning | Needs |
| --- | --- | --- |
| `research` | Facts checked on official pages; no adapter yet | Entry with `verified.date` and `verified.source` |
| `listed` | Users can find it and follow the setup steps | Adapter live for at least A0; test connection works |
| `tested` | Passes the conformance checks for its methods (§10) | Sandbox or demo account run in CI |
| `partner` | Signed agreement with TradeGlot | Contract; shown with a partner label, never as a recommendation to trade |

Setup ranking when a user picks an entry: OAuth or hosted MCP sign-in first, then restricted API key with guided steps, then EA or webhook. Each method shows its estimated minutes and what the user needs (an account, 2FA, a desktop terminal).

## 10. Partner checklist (conformance)

A partner or adapter reaches `tested` when it shows:
1. Sign-in by the preferred method in §3; no password collection; revoke works both ways.
2. No withdrawal or transfer capability reachable through the connection.
3. Decimal strings, UTC times and TradeGlot instrument ids in every payload (schema validation).
4. Idempotent order creation (repeat key, same result) and a working cancel.
5. Signed webhooks verified, replay outside 5 minutes rejected, duplicate `id` ignored.
6. Stream gap refill from REST; stale data marked.
7. Errors mapped to problem codes; rate limits respected.
8. For `execution_venue`: order ticket data includes the venue's legal name and license number.

## 11. Never

- No tool, endpoint or event that withdraws, transfers or moves funds out of an account.
- No copy trading, master lists or following other people's signals inside TradeGlot.
- No fee per order, per lot or on profit.
- No AI order on real money outside the user's own A2 approval or A3 mandate; none at all in Phase 1.
- No profit promise in any partner listing; every listing that can trade shows the risk warning.

## 12. Checker

`python3 scripts/check_schemas.py` validates the examples and refuses an entry that can withdraw, an entry without a stated withdrawal rule, and a webhook event of an unknown type. Partner conformance runs (§10) will join `conformance/` when the API is live.

Changes follow the proposal process in [`proposals/`](../../proposals/README.md).

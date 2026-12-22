# 0001: First stable versions of TGS-1, TGS-3, TGS-8 and TGS-13

- Standard: TGS-1, TGS-3, TGS-8, TGS-13
- Status: Accepted with the 1.0 release
- Author: the maintainers
- Comment period ends: none for a first version (see [the process](README.md#index)); later changes have one

## Problem

These standards have a normative text, a schema or conformance cases, and an implementation, but were still labeled drafts. Nobody could build on them without expecting names to change.

## Proposal

Version 1.0 for the four, with these changes to the drafts:

| Standard | Change |
| --- | --- |
| TGS-1 | Points to Glot 1.0. The grammar and the 121 conformance cases are unchanged. |
| TGS-3 | Source packages (`bytecodeVersion` 0) are described, because they are what tools build today; `cost` and `portability` belong to compiled packages only. The signature covers the 32 hash bytes, and `keyId` is the SHA-256 of the raw public key. A signed test vector. |
| TGS-8 | Points to Glot Candle Format 1.0. |
| TGS-13 | `take_profit` may be `null`. `modify` changes only stop and target, and its stop distance may be zero or negative. `order.type` is `market` or `limit`; `stop` is removed because no field carried its trigger price. The key set URL, rotation and the receiver's checks are described. A signed test vector. |

TGS-6 stays a draft: the public partner API it describes is not live. TGS-2, 4, 5, 7, 9, 10 and 11 stay planned.

## Compatibility

First stable versions, so no major version is replaced. A TGS-13 message that validated against the draft still validates, except an order of type `stop`, a limit order without a price, a `modify` or `cancel` with a size, or a `close` with a stop, a target or no size.

## Conformance cases

TGS-1: 121 cases, all passed by the reference implementation. TGS-3 and TGS-13: `test-vector.json` with canonical form, hash and Ed25519 signature, verified by `scripts/check_schemas.py`. TGS-8: the example dataset and tests of glot-candle-format.

## Alternatives considered

- **Release everything at once.** Refused: a 1.0 label on a standard without an implementation would promise something nobody has tried.
- **Keep the drafts until every comparison with Pine Script and MetaTrader 5 is made.** Refused: those comparisons can change conversion tables, not the Glot rules (glot-spec decisions.md item 1.130).

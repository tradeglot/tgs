# TGS-7: Execution adapter

Status: Planned

## Scope

The interface between a strategy runtime and a broker or exchange: order lifecycle, idempotency keys, reconciliation, error mapping, and a conformance suite that a licensed broker runs before it connects.

## Normative text

Will include the MetaTrader 5 parity suite ([`conformance/mt5-parity/`](../conformance/mt5-parity/README.md)).

## Automatic checker

The adapter conformance suite, run against a broker's test server.

Every standard has a checker that runs in CI, in the editor and when a package is submitted. Changes follow the proposal process in [`proposals/`](../proposals/README.md).

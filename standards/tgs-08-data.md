# TGS-8: Data

Status: 1.0

## Scope

The open candle store (Glot Candle Format), the canonical symbol catalog (`TG:FX:XAUUSD`, `TG:EQ:US:AAPL`, ...) and the time model.

## Normative text

[glot-candle-format](https://github.com/tradeglot/glot-candle-format) version 1.0 is the normative text, schema and reference library for stored bars and ticks. Canonical symbols are defined in the [Glot spec](https://github.com/tradeglot/glot-spec/blob/main/spec/stdlib/data-and-trading/02-data-data-symbols-symbol-info.md), the time model in [glot-spec](https://github.com/tradeglot/glot-spec/blob/main/spec/stdlib/core/05-time.md). A public symbol catalog is planned and is not part of 1.0.

## Automatic checker

`glot_candle_format check` on every dataset.

Every standard has a checker that runs in CI, in the editor and when a package is submitted. Changes follow the proposal process in [`proposals/`](../proposals/README.md).

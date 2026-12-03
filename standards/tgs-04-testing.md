# TGS-4: Strategy testing

Status: Planned

## Scope

In-language unit tests, the standard backtest, out-of-sample validation, trial counting, the repaint check, and the minimum results before a strategy can be listed.

## Normative text

The report format is already published as [glot-report-schema](https://github.com/tradeglot/glot-report-schema) (in-sample and out-of-sample results always together).

## Automatic checker

`glot test`, `glot backtest` and the report validator.

Every standard has a checker that runs in CI, in the editor and when a package is submitted. Changes follow the proposal process in [`proposals/`](../proposals/README.md).

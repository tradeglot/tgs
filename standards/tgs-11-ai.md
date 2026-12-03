# TGS-11: AI

Status: Planned

## Scope

MCP tools, AI permissions, the live-order boundary (AI never places a real-money order and a language model is never in the real-time decision loop), and the skill format.

## Normative text

The tool list is published in [glot-mcp](https://github.com/tradeglot/glot-mcp); skills in [glot-skills](https://github.com/tradeglot/glot-skills).

## Automatic checker

A check that no MCP tool or skill can place, change or confirm an order.

Every standard has a checker that runs in CI, in the editor and when a package is submitted. Changes follow the proposal process in [`proposals/`](../proposals/README.md).

# TGS-11: AI

Status: Planned

## Scope

MCP tools, AI permissions, the live-order boundary (AI places a real-money order only within the level the user granted for that account (read, draft, approve each order, or a signed mandate), checked outside the model; it never withdraws or moves funds; a language model is never in the tick-level decision loop), and the skill format.

## Normative text

The tool list is published in [glot-mcp](https://github.com/tradeglot/glot-mcp); skills in [glot-skills](https://github.com/tradeglot/glot-skills).

## Automatic checker

A check that no MCP tool or skill can place, change or confirm an order outside the user's granted level, approve on the user's behalf, change a mandate, or move funds.

Every standard has a checker that runs in CI, in the editor and when a package is submitted. Changes follow the proposal process in [`proposals/`](../proposals/README.md).

<!-- tradeglot:header -->
<div align="center">

# TradeGlot Standards (TGS)

**Numbered, versioned standards behind the Glot language, each with an automatic conformance checker.**

[![Status](https://img.shields.io/badge/1.0-TGS--1%2C%203%2C%208%2C%2013-0b1f3a)](#status)
[![License](https://img.shields.io/badge/license-CC%20BY%204.0%20%7C%20Apache%202.0-blue)](LICENSE)
[![Part of TradeGlot](https://img.shields.io/badge/part%20of-TradeGlot-0b1f3a)](https://github.com/tradeglot)

[Language spec](https://github.com/tradeglot/glot-spec) · [All repositories](https://github.com/tradeglot) · [tradeglot.com](https://tradeglot.com)

</div>
<!-- /tradeglot:header -->

TGS is the numbered, versioned set of standards behind Glot: the language, packages, testing, conversion, data, interfaces, AI rules and signals. Developers, integrating brokers and AI tools build against the same written rules, and every standard comes with an automatic checker.

<a id="status"></a>

> **TGS-1, TGS-3, TGS-8 and TGS-13 are at version 1.0**: within 1.x they only add ([proposal 0001](proposals/0001-first-stable-versions.md)). TGS-6 is a draft, and the others are planned. The table says which. Glot Studio is in beta.

## The standards

| No. | Standard | Status | Normative text |
| --- | --- | --- | --- |
| [TGS-1](standards/tgs-01-language.md) | The Glot language | **1.0** | [glot-spec](https://github.com/tradeglot/glot-spec); conformance cases in [`conformance/tgs-01/`](conformance/tgs-01/) |
| [TGS-2](standards/tgs-02-code-style.md) | Glot code style | Planned | |
| [TGS-3](standards/tgs-03-package/README.md) | Product package (`.glotpkg`) | **1.0** | This repository, with manifest schema |
| [TGS-4](standards/tgs-04-testing.md) | Strategy testing | Planned | Report format in [glot-report-schema](https://github.com/tradeglot/glot-report-schema) |
| [TGS-5](standards/tgs-05-conversion.md) | Conversion from Pine Script and MQL | Planned | Mappings in [glot-spec](https://github.com/tradeglot/glot-spec) |
| [TGS-6](standards/tgs-06-api/README.md) | API and events | Draft 0.1 (proposal) | This repository, with catalog and webhook schemas; engine interface in [glot-engine-protocol](https://github.com/tradeglot/glot-engine-protocol) |
| [TGS-7](standards/tgs-07-execution-adapter.md) | Execution adapter | Planned | |
| [TGS-8](standards/tgs-08-data.md) | Data | **1.0** | [glot-candle-format](https://github.com/tradeglot/glot-candle-format) |
| [TGS-9](standards/tgs-09-interface.md) | Interface | Planned | |
| [TGS-10](standards/tgs-10-security.md) | Security and compliance | Planned | |
| [TGS-11](standards/tgs-11-ai.md) | AI | Planned | Tools in [glot-mcp](https://github.com/tradeglot/glot-mcp), skills in [glot-skills](https://github.com/tradeglot/glot-skills) |
| [TGS-13](standards/tgs-13-signals/README.md) | Signals | **1.0** | This repository, with message schema |

TGS-12 covers internal engineering process and is not published.

Some rules hold across every standard: AI places a real-money order only within the authority the user grants (checked outside the model, never moving funds) and a language model is never in the tick-level decision loop; real money always carries a gold label and a confirmation step, paper trading a teal label; numbers use the international format (4,116.40); no standard allows a promise of profit.

## Layout

| Path | Content | License |
| --- | --- | --- |
| `standards/` | One file or folder per standard, with schemas and examples where the standard carries data | CC BY 4.0 (text), Apache 2.0 (schemas) |
| `conformance/` | Conformance suites: case files and expected results ([format](conformance/README.md)) | Apache 2.0 |
| `proposals/` | The change process and accepted proposals | CC BY 4.0 |
| `scripts/` | `run_conformance.py` (run the suites), `check_schemas.py` (validate examples) | Apache 2.0 |

## Check

```bash
python3 scripts/run_conformance.py --validate          # case files
python3 scripts/run_conformance.py --glot path/to/glot # run the suites against an implementation
python3 -m pip install jsonschema cryptography && python3 scripts/check_schemas.py
```

Contributions need a signed [CLA](CLA.md); see [CONTRIBUTING.md](CONTRIBUTING.md). Names and logos: [TRADEMARKS.md](TRADEMARKS.md).

Trading involves risk of loss. Nothing in these standards is investment advice.

<!-- tradeglot:footer -->
## Part of the Glot language project

Glot is the trading language of [TradeGlot](https://tradeglot.com), the platform that connects traders' accounts, code and AI tools in one place. Glot brings Pine Script and MQL ideas into one deterministic, AI-friendly language; try it in [Glot Studio (Beta)](https://studio-preview.tradeglot.com/). Each repository states its own version and status.

<details>
<summary>All open repositories</summary>

| Area | Repository | What it is |
| --- | --- | --- |
| Language and standards | [glot-spec](https://github.com/tradeglot/glot-spec) | The language specification and grammar |
|  | **tgs** (this repository) | TradeGlot Standards and conformance suites |
| Formats and protocols | [glot-engine-protocol](https://github.com/tradeglot/glot-engine-protocol) | Front end to engine protocol and TypeScript client |
|  | [glot-report-schema](https://github.com/tradeglot/glot-report-schema) | Backtest report format and validator |
|  | [glot-candle-format](https://github.com/tradeglot/glot-candle-format) | Market data format and Python library |
| Building blocks | [glot-charts](https://github.com/tradeglot/glot-charts) | Financial chart library for the web |
|  | [glot-extension-api](https://github.com/tradeglot/glot-extension-api) | API for Glot Studio extensions |
|  | [glot-extension-samples](https://github.com/tradeglot/glot-extension-samples) | Sample extensions |
|  | [glot-studio](https://github.com/tradeglot/glot-studio) | Open web IDE for Glot |
|  | [glot-sdk](https://github.com/tradeglot/glot-sdk) | TypeScript, Python and Go SDKs |
| AI and learning | [glot-mcp](https://github.com/tradeglot/glot-mcp) | MCP server interface for AI assistants |
|  | [mcp-hub](https://github.com/tradeglot/mcp-hub) | Hosted TradeGlot MCP server: setup and tools |
|  | [glot-skills](https://github.com/tradeglot/glot-skills) | Agent Skills for writing Glot |
|  | [glot-examples](https://github.com/tradeglot/glot-examples) | Sample indicators and strategies |
|  | [vscode-glot](https://github.com/tradeglot/vscode-glot) | VS Code extension |

</details>
<!-- /tradeglot:footer -->

# tgs: rules for AI agents and developers

TradeGlot Standards (TGS-1..13, TGS-12 internal and not here): standard texts, schemas, conformance suites and the proposal process.

## Commands
| Task | Command |
| --- | --- |
| Check before reporting done | `just check` (case files, schemas, repository checks) |
| Run the suites against an engine | `python3 scripts/run_conformance.py --glot path/to/glot` |
| Run one case | `python3 scripts/run_conformance.py --glot glot --only ema-cross` |
| Validate schema examples | `python3 scripts/check_schemas.py` (needs `pip install jsonschema cryptography`) |

## Layout
| Path | Responsibility |
| --- | --- |
| `standards/tgs-NN-*.md` | One standard per file: status, scope, where the normative text is, checker |
| `standards/tgs-03-package/`, `standards/tgs-13-signals/` | Standards that carry data: text, `*.schema.json`, `example-*.json` |
| `conformance/<suite>/<case>/` | `case.json` plus program, bars and expected output ([format](conformance/README.md)) |
| `proposals/` | Process and numbered proposals |

## Rules
- TGS-1, TGS-3, TGS-8 and TGS-13 are at 1.0: only additions (`proposals/README.md`). Test keys in `test-vector.json` are public on purpose; never use them for anything else.
- A standard, its schema and its conformance cases change in the same pull request; behavior changes go through a proposal.
- Every expected value in a case is worked out by hand from the spec and explained in `why`; never paste an engine's output without checking it.
- Within a major version only additions. Changing a field's meaning is a new major version.
- No standard may let AI place a real-money order outside the authority the user grants (TGS-11), move funds, or promise profit.
- Public repository rules: no internal paths, records or plan details (`python3 scripts/check_public.py`).
- Docs, comments and commits in US English; numbers in the international format.

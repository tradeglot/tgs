# Conformance suites

Each standard that describes behavior has a suite of cases here. An implementation conforms when every case of the suite passes. The Glot reference implementation runs these suites before every release.

| Folder | Standard | Status |
| --- | --- | --- |
| [`tgs-01/`](tgs-01/) | TGS-1, the Glot language: indicator values bar by bar, strategy reports, syntax errors | 25 cases |
| [`mt5-parity/`](mt5-parity/README.md) | TGS-7, MetaTrader 5 parity of the MT5 fill model and the bar builder | Planned |

## Case format

A case is a folder `<suite>/<name>/` with a `case.json` and the files it names:

| Field | Meaning |
| --- | --- |
| `id` | `<suite>/<name>`, the same as the folder |
| `standard` | The standard the case belongs to, for example `TGS-1` |
| `kind` | `run` (an indicator: plotted values per bar), `backtest` (a strategy: report fields) or `check` (diagnostics only) |
| `program` | The Glot source file |
| `data` | Bars as CSV: `time` in Unix milliseconds, then `open`, `high`, `low`, `close`, optional `volume` |
| `others` | Optional: bars of other symbols as `{"SYMBOL": "file.csv"}`, for `data.series` and a `universe` (passed as `--with SYMBOL=FILE.csv`) |
| `expected` | `run`: a CSV with one column per plot (empty cell = `na`); `backtest`: a JSON object from dotted report paths to values (a number in a path indexes a list, as in `warnings.0.code`) |
| `tolerance` | `run` only: relative tolerance for numbers (default 1e-9) |
| `options` | `backtest` only: `costs` (`"none"`) and `inSamplePct` |
| `expectFailure`, `expectLocation` | `check` only: the check must fail and report `line:column` |
| `why` | How the expected values follow from the specification, worked out by hand |

Every expected value is worked out by hand from the specification before a case is added; `why` shows the arithmetic, so a reviewer can check it without running anything.

## Run the suites

```bash
python3 scripts/run_conformance.py --validate              # case files only
python3 scripts/run_conformance.py --glot path/to/glot     # run every case
python3 scripts/run_conformance.py --glot glot --only ema  # run matching cases
```

The runner calls `glot run`, `glot backtest` and `glot check`. To test another implementation, put a wrapper with the same arguments first.

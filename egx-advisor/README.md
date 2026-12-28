# EGX Advisor

One offline Arabic HTML file: daily decision, position size, exit level, paper portfolio and the evidence behind them. The user adds the official daily bulletin (DiscDoc_ID1022, Arabic or English) and the app does the rest in the browser. Nothing is sent anywhere.

- `PROTOCOL.md` frozen rules and acceptance criteria; `RESULTS.md` what came out.
- `src/engine.js` rules and paper book; `src/parser.js` bulletin reader; `src/app.html` interface; `build.mjs` packs them.
- `research/` the Python study. Set `EGX_DB` to the R26 database and `EGX_WORK` to an output folder; run `run.py T1` (also T2, B1, H1, P1), then `evid.py` and `export.py`; `gate.py` measures the go-live gate.
- `npm test` runs the engine tests. `node test/parity.cjs <EGX_WORK>` replays all history through the app engine and compares every T2 trade with the study.

Surge trial: `PROTOCOL_P2.md`, `RESULTS_P2.md`, and `research/surge*.py`. It runs in its own tab as a paper log, apart from the main book. `node test/surge_parity.cjs <EGX_WORK>` compares it with the study.

The price database, exported state and built HTML hold prices and must not be committed: this repository is public.

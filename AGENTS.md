# PuzzleKit

Build a Python library that solves puzzle URLs with the pinned Rust cspuz
backend and exports verified answers as native pzpr FileIO and pzpr-trace
state.

- v0.4.1 moves question-board ownership to pinned Rust pzprst. Follow
  [the migration contract](docs/V041_PZPRST_MIGRATION.md) for exporter migrations. All pzpr inputs now use Rust before solving, without per-puzzle Python
  prechecks or solver capability gates. Existing Python parsers are only
  transitional dependencies of old exporters. The migrated
  `family='pzprst'` adapters retain an opaque Rust `PzprBoard`; Python only
  translates cspuz answer facts. Do not add Python question codecs, rebuild
  `Puzzle` objects or handwrite FileIO for migrated families. Legacy shared
  helpers remain only while unmigrated callers need them.
- Keep the public API centered on puzzle URLs and `PuzzleResult`. Preserve the
  cspuz board and keep dataset-text conversion outside the solver.
- Register each verified puzzle in `src/puzzlekit/registry.py`. Share
  codecs where rules and encodings agree. Upstream dispatch alone establishes
  board support. FileIO support requires verification against custom pzprjs.
- Preserve clues, rules and unknown marks across formats. Add only cases that
  exercise distinct behavior in `tests/fixtures/adapters/<puzzle_name>.json`.
- Run `python -m pytest -q` on the current extension after changes. Use
  Node 24+ and the custom pzprjs checkout to verify state export. Report
  skipped checks.
- Update the [compatibility guide](docs/ADAPTERS.md) when support changes.
  Follow the [contributor guide](docs/CONTRIBUTING.md) for the adapter workflow.
- `docs/PUZZLES.md` and the README summary are generated: after changing adapters
  run `python scripts/puzzle_table.py render --write` (CI checks it). Dataset
  columns come from `docs/puzzle_table.json`, refreshed with `... collect`.

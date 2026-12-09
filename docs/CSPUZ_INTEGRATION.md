# cspuz integration

`solve_url()` is an alias for `solve()`. The Python extension in
`rust/src/lib.rs` calls the pinned `cspuz_solver_backend::decode_and_solve`.
All pzpr URL inputs are imported by the pinned pzprst board, independently of
adapter registration or cspuz support. Python does not call per-puzzle parsers
before solving. cspuz receives the canonical URL; only after a URL error is the
original body tried once with the canonical puzzle token. Solver errors propagate.
Other input formats follow upstream dispatch. `supported_puzzles()` reports the
upstream solve list, not an import allowlist.

All 137 registered puzzle adapters also export through the opaque Rust `PzprBoard`:
Python translates answer facts into player marks, and pzprst writes FileIO.
For shading puzzles whose clue cells are necessarily white but omitted by cspuz,
Rust marks those cells on its cloned board before applying the solver facts.
Rust also derives forced borders and polyomino shapes from the original board and
confirmed solver facts. See the
[v0.4.1 architecture contract](V041_PZPRST_MIGRATION.md).
Verified FileIO and state coverage is listed in [adapter compatibility](ADAPTERS.md).

`PuzzleResult.board` retains cspuz's rendering data and `board_json` exposes
it as JSON. The board's coordinates and item types follow the solver's
rendering conventions. For example, cell centers use coordinates
`(y=2*r+1, x=2*c+1)` on Nurikabe's doubled grid.

| Status | Meaning |
| --- | --- |
| `unique` | The model has a unique assignment of its answer variables. |
| `multiple` | The model has multiple assignments. Verified adapters export the facts common to all solutions and leave unknown marks blank. |
| `no_solution` | The model is unsatisfiable. The board can still contain clues. |
| `unknown` | The backend reports that uniqueness information is unavailable. |

`has_solution` and `unique` are booleans when known and `None` when
undetermined. `is_solved` is true for a unique result.

Invalid or unsupported inputs raise `ValueError`. Backend panics surface as
`RuntimeError`.

For `unique` and `multiple` results with a verified adapter, `to_pzpr()`
maps the board into native FileIO containing clues and player marks.
`to_state()` encodes its UTF-8 bytes with raw DEFLATE and unpadded URL-safe
Base64. `to_trace_url()` adds that state to the normalized puzzle path.
These exports raise `ValueError` when the adapter or an exportable result
is unavailable.

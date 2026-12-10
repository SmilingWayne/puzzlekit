# Releasing

Releases are built and published by `.github/workflows/publish.yml` when a
`vX.Y.Z` tag is pushed. The tag must match the package version and point to a
commit in `main`'s history. Manual runs build and test the same wheels and sdist
without publishing, even when a tag is selected.

Pull requests run **PR CI**: Python 3.10/3.14 source tests, a package build check,
pzpr-trace state checks and the generated puzzle table check (four jobs).
Merging to `main` does not trigger another build. Full platform builds run only
on version tags or a manual **Build wheels and publish** run.

## One-time setup

- **Repository secret** `PYPI_API_TOKEN`: a PyPI API token. Scope it to the
  `puzzlekit` project (the project already exists on PyPI).
- **GitHub environment** `pypi` (Settings → Environments). The publish job
  runs in it, so you can require a manual approval before anything is uploaded.

## Before tagging

1. Set `version` in `pyproject.toml` to the release (for example `0.4.1`, not
   `0.4.1.dev0`). Keep `rust/Cargo.toml` in step.
2. Refresh the puzzle table if adapters or data changed:
   ```sh
   python scripts/puzzle_table.py collect          # needs sibling pzprjs and puzzlekit-dataset
   python scripts/puzzle_table.py render --write
   ```
3. Run `python -m pytest -q` with Node 24+ and a built custom pzprjs
   (`PUZZLEKIT_PZPRJS`), so the state checks are not skipped.
4. Open a pull request to `main`, wait for **PR CI**, then merge it. For changes
   to native dependencies or packaging, manually run **Build wheels and publish**
   on the development branch to check all platforms before merging.

## Publish

```sh
git switch main
git pull --ff-only origin main
git tag v0.4.1
git push origin v0.4.1
```

The workflow checks the tag version and its ancestry on `main` before building.
Each of the four platform jobs builds an `abi3` wheel on Python 3.10 and tests
it, then installs and tests that wheel on Python 3.14 using the same runner.
macOS therefore needs one runner allocation rather than separate build and test
allocations. Only tested wheels are uploaded as artifacts.

A tag run has seven jobs: the release check, four platform builds and tests,
the sdist build, and publication. A manual run executes the first six and skips
publication. After all builds and tests pass, `twine check` validates the
artifacts and those same files are uploaded to PyPI.

PyPI never accepts the same version twice; a failed or wrong release needs a
new version number.

## After publishing

1. Check an install from PyPI in a clean environment:
   ```sh
   uv venv && uv pip install puzzlekit==0.4.1
   .venv/bin/python -c "import puzzlekit; print(puzzlekit.solve('https://puzz.link/p?nurikabe/2/2/1i').status)"
   ```
2. Create a GitHub release for the tag.
3. Run **Deploy Docs** to publish the documentation.
4. Bump `pyproject.toml` to the next `.dev0` version.

## Bumping pzprjs

The `pzpr-state` CI job builds a pinned revision of
[pzprjs-trace](https://github.com/SmilingWayne/pzprjs-trace)
(`PZPRJS_REF` in `ci_pr.yml`). Move the pin only after the state tests pass
against the new revision.

Intel Mac wheels are excluded starting with v0.4.1. The wheel matrix retains
Linux x86_64/ARM64, Windows x86_64 and Apple silicon macOS; source distributions
remain available. See [the architecture contract](V041_PZPRST_MIGRATION.md).

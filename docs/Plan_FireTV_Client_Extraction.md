# FireTV Client Repository Extraction Plan

## Status

Implemented on `feat/extract-firetv-client`. The public repository is live, the package is pinned as a parent-repository submodule, and a clean checkout passed build and test validation. No PyPI release has been made.

## Goal

Move the standalone asynchronous Python client from this repository into its own GitHub repository, then include that repository here as a submodule at the existing `firetv_client/` path. Keep the existing Python import name (`firetv_client`) and make the standalone repository independently understandable, buildable, and testable.

## Destination

- Repository: [truthencode/grimblewyre-firetv](https://github.com/truthencode/grimblewyre-firetv), public.
- Distribution name: `grimblewyre-firetv`; Python import name: `firetv_client`.
- The parent repository keeps the submodule at `firetv_client/`.

## Plan

1. **Resolve repository and package decisions**
   - [x] EX.1 Confirm the GitHub repository name and visibility.
   - [x] EX.2 Confirm the distribution name (`grimblewyre-firetv`) and public import name (`firetv_client`); align ADR-07's provisional PyPI naming and examples.
   - [x] EX.3 Use the MIT license, consistent with the original `firetv-remote` POC; update ADR-05 and include appropriate attribution before publication.
   - [x] EX.4 Preserve source-file history where possible when extracting the package. Perform history extraction in an isolated clone and verify it; the parent repository retains its full history either way.

2. **Create and populate the standalone repository**
   - [x] EX.5 Create the repository and copy only maintained package sources, tests, and required packaging/configuration files from `firetv_client/`.
   - [x] EX.6 Add a project README covering purpose, current development status, installation/build, basic usage, testing, supported Python version, limitations, and links back to GrimbleWyre.
   - [x] EX.7 Add an MIT `LICENSE` and any required attribution notices.
   - [x] EX.8 Exclude generated artifacts and local state, including `dist/`, `*.egg-info/`, `.pytest_cache/`, and `__pycache__/`.
   - [x] EX.9 Add a Python-focused `.gitignore`, using the [Python template](https://www.toptal.com/developers/gitignore/api/python) as a starting point and retaining exclusions relevant to this package.

3. **Make the package work as an independent repository**
   - [x] EX.10 Make package discovery/build configuration work from the new repository root while keeping `import firetv_client` usable from the parent checkout and from an installed distribution.
   - [x] EX.11 Remove the machine-specific absolute path from `tests/simple_test.py`; make tests runnable from a clean checkout using documented project setup.
   - [x] EX.12 Reconcile `pyproject.toml` and `setup.py` so project metadata has one clear source of truth.
   - [x] EX.13 Build and install the distribution in a clean environment, run the package tests, and verify imports both from the parent checkout and from an installed package.

4. **Publish the initial repository state and replace the in-tree package**
   - [x] EX.14 Push the standalone sources and required project files to the new repository before changing the parent checkout.
   - [x] EX.15 On a dedicated parent-repository branch, remove the tracked `firetv_client/` directory and add the new repository as a submodule at that same path, pinned to the initial tested commit.
   - [x] EX.16 Verify `.gitmodules` records the intended URL and `git submodule status` shows the pinned revision. Keep the replacement scoped to the package directory; do not disturb other submodules or unrelated worktree changes.

5. **Update references and verify a clean checkout**
   - [x] EX.17 Update the root README to describe and link the standalone client repository.
   - [x] EX.18 Update `Plan_Architecture.md` to describe the client as a submodule and link this plan/repository; mark repository-extraction work complete only after the submodule is in place.
   - [x] EX.19 Update ADR-07's repository, distribution, and release references, and resolve ADR-05's library-license status.
   - [x] EX.20 Update any remaining package-path or local-setup references discovered during implementation.
   - [x] EX.21 Clone the parent repository, apply the submodule change, initialize the submodule, build/install the client, run its tests, and confirm the parent documentation and package links resolve.

## Completion criteria

- The client has a standalone repository with maintained source, tests, packaging files, README, and the agreed license.
- The parent contains the client only as a submodule at `firetv_client/`, pinned to a tested commit.
- `import firetv_client` and package installation work without machine-specific paths.
- A fresh recursive clone of the parent can build and test the client using the documented steps.
- Parent README, architecture plan, ADR-05, and ADR-07 consistently describe and link the extracted client.

# FireTV Client `src` Layout Migration Plan

## Status

Implementation in progress; tracked by [adarro/grimblewyre-firetv#1](https://github.com/adarro/grimblewyre-firetv/issues/1). Parent-repository changes are tracked by [adarro/grimblewyre#4](https://github.com/adarro/grimblewyre/issues/4).

## Goal

Move the Python package from the repository root into `src/firetv_client/`, while keeping the distribution name `grimblewyre-firetv` and import name `firetv_client`. Make installation and testing work from clean checkouts and document workflows for common virtual-environment managers.

This follows the [Python Packaging User Guide's src-versus-flat-layout discussion](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/).

## Current and target layout

Before this migration, package modules lived at the repository root and `pyproject.toml` mapped that root to `firetv_client`. The current target keeps the project installed before tests, while allowing normal pytest collection.

Target layout:

```text
grimblewyre-firetv/
├── pyproject.toml
├── README.md
├── LICENSE
├── src/
│   └── firetv_client/
│       ├── __init__.py
│       ├── client.py
│       ├── const.py
│       └── errors.py
└── tests/
    ├── mock_firetv_simple.py
    ├── simple_test.py
    └── test_firetv_library.py
```

Keep the public Python import unchanged. The `src/` directory is a source root, not a Python namespace package; `firetv_client` remains the importable package.

## Work plan

1. **Move and configure the package**
   - SRC.1 Move the package modules into `src/firetv_client/`; keep tests at the repository root under `tests/`.
   - SRC.2 Update setuptools configuration in `pyproject.toml` to discover packages from `src/`. Keep distribution metadata and the test extra intact.
   - SRC.3 Remove obsolete flat-layout package files from the repository root and check that no code imports from the checkout by manipulating `sys.path`.

2. **Update installation and test workflows**
   - SRC.4 Ensure every test workflow first installs the project and its `test` extra into the active environment using an editable install.
   - SRC.5 Run tests from the repository root with `python -m pytest`. Remove the current `--rootdir=tests --import-mode=importlib` workaround if the new layout allows normal pytest collection; retain and explain a special option only if validation proves it is still needed.
   - SRC.6 Document how to start the mock device in one terminal and run tests in another terminal using the same environment. Tests must not require a physical Fire TV.
   - SRC.7 Verify that imports resolve from the installed/editable package, not the repository root. Verify a built wheel contains `firetv_client/...` and the sdist contains `src/firetv_client/...`.

3. **Document environment-manager workflows**
   - SRC.8 Add concise setup and test instructions to the client README for the workflows below. Use Python 3.12 in examples; the package metadata continues to support Python 3.8 and newer.
   - SRC.9 Add Podman image targets for pip/venv, uv, Poetry, and Conda. Each target must be independently buildable and run the complete mock-backed test suite.
   - SRC.10 Validate each documented command sequence against a clean environment and note any platform-specific activation command.

4. **Coordinate consumers**
   - SRC.11 Track and complete the parent-repository changes in the separate parent issue before updating the parent submodule pin.
   - SRC.12 Confirm a fresh checkout can install, import, build, and test the client without relying on the flat source layout.

## Environment setup and testing

Use the same environment for installation, the mock server, and pytest. Start the mock server in terminal 1; keep it running while tests execute in terminal 2. Run commands from the `grimblewyre-firetv` repository root.

### Standard library `venv` and pip

See the [Python `venv` documentation](https://docs.python.org/3/library/venv.html) for platform-specific activation details.

```shell
# Linux/macOS
python3.12 -m venv .venv
source .venv/bin/activate

# Windows PowerShell alternative:
# py -3.12 -m venv .venv
# .venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

In terminal 1:

```shell
python tests/mock_firetv_simple.py
```

In terminal 2:

```shell
python -m pytest
```

### uv

See the [uv project environment documentation](https://docs.astral.sh/uv/concepts/projects/sync/).

```shell
uv venv --python 3.12

# Activate .venv using the platform-specific command above, then:
uv pip install -e ".[test]"
```

Run the mock-server and pytest commands from the `venv` section in activated terminals. Alternatively, use `uv run --extra test` to run a command in uv's project environment.

### Poetry

See [Poetry's basic usage documentation](https://python-poetry.org/docs/basic-usage/) for environment and install options.

```shell
poetry env use 3.12
poetry install --extras test
```

In terminal 1 run `poetry run python tests/mock_firetv_simple.py`; in terminal 2 run `poetry run python -m pytest`.

### Conda or Mamba

See [Conda's environment management documentation](https://docs.conda.io/projects/conda/en/latest/user-guide/tasks/manage-environments.html).

```shell
conda create --name grimblewyre-firetv python=3.12 pip
conda activate grimblewyre-firetv
python -m pip install -e ".[test]"
```

Mamba can be used in place of `conda` for environment creation. In terminal 1 run `python tests/mock_firetv_simple.py`; in terminal 2 run `python -m pytest`. Alternatively, use `conda run -n grimblewyre-firetv ...` for each command.

### Podman

To try these workflows without installing the managers on the host, build and run the corresponding isolated target described in [`containers/README.md`](../firetv_client/containers/README.md). Each run installs the project, starts the mock Fire TV, and executes pytest inside the container.

## Acceptance criteria

- Package modules are only under `src/firetv_client/`; importing `firetv_client` still works.
- An editable install and a built wheel both expose the same public package and metadata.
- A clean environment can install the test extra, start the mock service, and run the complete test suite without hardware.
- The README contains tested setup and test commands for `venv`/pip, uv, Poetry, and Conda/Mamba.
- Podman targets provide isolated, independently buildable test environments for each documented manager.
- The parent-repository migration is covered by its own issue and validated before the submodule pin is advanced.

# simple-rsync

Simple Python interface for `librsync`, implemented in Rust with [PyO3](https://pyo3.rs/) and built with [maturin](https://www.maturin.rs/).

## Install

```bash
pip install simple-rsync
# or with uv
uv add simple-rsync
```

Requires Python 3.10+.

## Usage

```python
from pathlib import Path
from simple_rsync import delta, patch, signature

base_file = Path("base")
new_file = Path("new")
signature_file = Path("sig")
delta_file = Path("delta")
result_file = Path("result")

signature(base_file, signature_file, block_len=1024, strong_len=8)
delta(new_file, signature_file, delta_file)
patch(base_file, delta_file, result_file)

assert new_file.read_bytes() == result_file.read_bytes()
```

All functions accept `str` or `os.PathLike` paths, release the GIL while performing file I/O and librsync operations, and return the number of bytes written.

## Development

Prerequisites:
- [Rust toolchain](https://rustup.rs/) (1.85+)
- C compiler (CMake is installed automatically via `uv` / PEP 517 build requirements)
- [uv](https://docs.astral.sh/uv/) (or Python 3.10+ with `maturin`)

```bash
# Sync dev environment and build the Rust extension
uv sync

# Run tests
uv run pytest

# Lint, format, and type-check
uv run ruff check .
uv run ruff format --check .
uv run mypy
cargo clippy --all-targets -- -D warnings

# Build a release wheel (abi3, compatible with Python 3.10+)
uv run maturin build --release
```

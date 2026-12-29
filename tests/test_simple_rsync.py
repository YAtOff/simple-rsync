import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from simple_rsync import LIBRSYNC_VERSION, __version__, delta, patch, signature

BLOCK_LEN = 1024
STRONG_LEN = 8


def _make_modified(base_bytes: bytes) -> bytes:
    return (
        os.urandom(512)
        + base_bytes[: 5 * 1024]
        + os.urandom(512)
        + base_bytes[5 * 1024 :]
        + os.urandom(512)
    )


def test_full_workflow_str_paths(tmp_path: Path) -> None:
    base_file = tmp_path / "base"
    base_bytes = os.urandom(1024 * 10 + 512)
    base_file.write_bytes(base_bytes)

    signature_file = tmp_path / "sig"
    sig_written = signature(str(base_file), str(signature_file), BLOCK_LEN, STRONG_LEN)
    assert sig_written > 0

    new_file = tmp_path / "new"
    new_bytes = _make_modified(base_bytes)
    new_file.write_bytes(new_bytes)

    delta_file = tmp_path / "delta"
    delta_written = delta(str(new_file), str(signature_file), str(delta_file))
    assert delta_written > 0

    result_file = tmp_path / "result"
    patch_written = patch(str(base_file), str(delta_file), str(result_file))
    assert patch_written == len(new_bytes)
    assert result_file.read_bytes() == new_bytes


def test_full_workflow_pathlib_and_defaults(tmp_path: Path) -> None:
    base_file = tmp_path / "base"
    base_bytes = os.urandom(1024 * 8)
    base_file.write_bytes(base_bytes)

    signature_file = tmp_path / "sig"
    signature(base_file, signature_file)

    new_file = tmp_path / "new"
    new_bytes = _make_modified(base_bytes)
    new_file.write_bytes(new_bytes)

    delta_file = tmp_path / "delta"
    delta(new_file, signature_file, delta_file)

    result_file = tmp_path / "result"
    patch(base_file, delta_file, result_file)

    assert result_file.read_bytes() == new_bytes


def test_concurrent_execution(tmp_path: Path) -> None:
    def run_once(idx: int) -> None:
        work = tmp_path / f"job_{idx}"
        work.mkdir()
        base = work / "base"
        sig = work / "sig"
        new = work / "new"
        dlt = work / "delta"
        out = work / "out"

        base_bytes = os.urandom(1024 * 16)
        new_bytes = _make_modified(base_bytes)
        base.write_bytes(base_bytes)
        new.write_bytes(new_bytes)

        signature(base, sig, block_len=BLOCK_LEN, strong_len=STRONG_LEN)
        delta(new, sig, dlt)
        patch(base, dlt, out)
        assert out.read_bytes() == new_bytes

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(run_once, range(8)))


def test_err_invalid_base_file(tmp_path: Path) -> None:
    signature_file = tmp_path / "sig"
    with pytest.raises(FileNotFoundError):
        signature(tmp_path / "nonexistent", signature_file, BLOCK_LEN, STRONG_LEN)


def test_err_invalid_signature(tmp_path: Path) -> None:
    signature_file = tmp_path / "sig"
    signature_file.write_bytes(os.urandom(100))
    new_file = tmp_path / "new"
    new_file.write_bytes(b"hello")
    delta_file = tmp_path / "delta"
    with pytest.raises(OSError):
        delta(new_file, signature_file, delta_file)


def test_err_invalid_delta(tmp_path: Path) -> None:
    base_file = tmp_path / "base"
    base_file.write_bytes(b"hello")
    delta_file = tmp_path / "delta"
    delta_file.write_bytes(os.urandom(100))
    result_file = tmp_path / "result"
    with pytest.raises(OSError):
        patch(base_file, delta_file, result_file)


def test_metadata() -> None:
    assert isinstance(__version__, str) and __version__
    assert LIBRSYNC_VERSION == "2.3.4"

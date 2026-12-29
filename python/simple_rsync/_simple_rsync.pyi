import os
from typing import TypeAlias

PathLike: TypeAlias = str | os.PathLike[str]

__version__: str
LIBRSYNC_VERSION: str

def signature(
    data_file_path: PathLike,
    signature_file_path: PathLike,
    block_len: int = 1024,
    strong_len: int = 8,
) -> int:
    """Compute the librsync signature of a file and write it to ``signature_file_path``.

    Returns the number of bytes written.
    """
    ...

def delta(
    data_file_path: PathLike,
    signature_file_path: PathLike,
    delta_file_path: PathLike,
) -> int:
    """Compute a librsync delta from ``data_file_path`` and ``signature_file_path``.

    Returns the number of bytes written.
    """
    ...

def patch(
    base_file_path: PathLike,
    delta_file_path: PathLike,
    result_file_path: PathLike,
) -> int:
    """Apply ``delta_file_path`` to ``base_file_path`` and write the output to ``result_file_path``.

    Returns the number of bytes written.
    """
    ...

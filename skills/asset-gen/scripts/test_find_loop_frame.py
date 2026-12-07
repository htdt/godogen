"""Regression tests for find_loop_frame.py."""

import contextlib
import importlib.util
import io
import json
import sys
from pathlib import Path

import numpy as np

MODULE_PATH = Path(__file__).with_name("find_loop_frame.py")
SPEC = importlib.util.spec_from_file_location("find_loop_frame", MODULE_PATH)
find_loop_frame = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(find_loop_frame)


def _run(tmp_path, monkeypatch, vectors):
    for n in vectors:
        (tmp_path / f"{n}.png").write_bytes(b"")
    monkeypatch.setattr(find_loop_frame, "embed", lambda p: vectors[int(p.stem)])
    monkeypatch.setattr(sys, "argv", [str(MODULE_PATH), str(tmp_path), "--skip", "0"])
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        find_loop_frame.main()
    return json.loads(out.getvalue().splitlines()[0])


def test_numbered_frames_are_ordered_numerically(tmp_path, monkeypatch):
    """Frame 10 must be reported as frame 10, not as the 2nd path in lexical order."""
    first = np.array([1.0, 0.0], dtype=np.float32)
    other = np.array([0.0, 1.0], dtype=np.float32)
    vectors = {n: (first if n in (1, 10) else other) for n in range(1, 13)}
    data = _run(tmp_path, monkeypatch, vectors)
    assert data["loop_frame"] == 10

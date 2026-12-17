"""Regression tests for the binary GIF pipeline of gif_builder.py.

These need numpy + Pillow + imageio (the real dependencies of the module), so
they SKIP where those are absent (the local hub python) and run for real in
CI, which installs the pinned versions. Substituting the libraries would
empty the test: frame composition IS the logic.
"""

import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("PIL.Image")
pytest.importorskip("imageio")

CORE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CORE))

from gif_builder import GIFBuilder  # noqa: E402


def _solid(color, size=(64, 64)):
    return np.full((size[1], size[0], 3), color, dtype=np.uint8)


def test_add_frame_resizes_and_converts():
    b = GIFBuilder(width=32, height=16, fps=10)
    b.add_frame(_solid((255, 0, 0), size=(100, 100)))
    assert b.frames[0].shape == (16, 32, 3)
    from PIL import Image as PILImage

    b.add_frame(PILImage.new("RGB", (32, 16), (0, 255, 0)))
    assert b.frames[1].shape == (16, 32, 3)


def test_add_frames_and_clear():
    b = GIFBuilder(width=8, height=8)
    b.add_frames([_solid((1, 2, 3), (8, 8)), _solid((4, 5, 6), (8, 8))])
    assert len(b.frames) == 2
    b.clear()
    assert b.frames == []


def test_deduplicate_collapses_only_nearly_identical():
    b = GIFBuilder(width=16, height=16)
    b.add_frames([_solid((200, 0, 0)) for _ in range(3)] + [_solid((0, 0, 200))])
    removed = b.deduplicate_frames()
    assert removed == 2
    assert len(b.frames) == 2


def test_optimize_colors_keeps_frame_count():
    b = GIFBuilder(width=16, height=16)
    b.add_frames([_solid((10, 20, 30)), _solid((200, 100, 50))])
    optimized = b.optimize_colors(num_colors=32, use_global_palette=True)
    assert len(optimized) == 2


def test_save_writes_a_readable_gif(tmp_path: Path):
    import imageio.v2 as imageio_v2

    b = GIFBuilder(width=32, height=32, fps=10)
    b.add_frames([_solid((255, 0, 0)), _solid((0, 0, 255))])
    out = tmp_path / "out.gif"
    info = b.save(out, num_colors=16)
    assert out.is_file() and out.stat().st_size > 0
    assert info["frame_count"] == 2
    assert info["dimensions"] == "32x32"
    frames = imageio_v2.mimread(str(out))
    assert len(frames) == 2
    assert np.array(frames[0]).shape[:2] == (32, 32)


def test_save_without_frames_raises(tmp_path: Path):
    with pytest.raises(ValueError):
        GIFBuilder().save(tmp_path / "x.gif")

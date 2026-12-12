"""Regression tests for grid_slice.py: edge pixels must not be dropped."""
import importlib.util
from pathlib import Path

from PIL import Image

MODULE_PATH = Path(__file__).with_name("grid_slice.py")
SPEC = importlib.util.spec_from_file_location("grid_slice", MODULE_PATH)
grid_slice = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(grid_slice)


def test_last_column_and_row_absorb_remainder():
    # 5x5 image in a 2x2 grid: 2px cells plus a 1px remainder per axis.
    assert grid_slice.cell_bounds(5, 5, 2, 2, 0) == (0, 0, 2, 2)
    assert grid_slice.cell_bounds(5, 5, 2, 2, 1) == (2, 0, 5, 2)
    assert grid_slice.cell_bounds(5, 5, 2, 2, 2) == (0, 2, 2, 5)
    assert grid_slice.cell_bounds(5, 5, 2, 2, 3) == (2, 2, 5, 5)


def test_slice_grid_preserves_every_source_pixel(tmp_path, capsys):
    src = tmp_path / "grid.png"
    img = Image.new("RGBA", (5, 5))
    for y in range(5):
        for x in range(5):
            img.putpixel((x, y), (x * 40, y * 40, 0, 255))
    img.save(src)

    out_dir = tmp_path / "out"
    grid_slice.slice_grid(src, out_dir, 2, 2, None)
    capsys.readouterr()

    cells = [Image.open(out_dir / f"{i + 1:02d}.png") for i in range(4)]
    # Reassembling the four crops must reproduce the original 5x5 image.
    rebuilt = Image.new("RGBA", (5, 5))
    for i, cell in enumerate(cells):
        x0, y0, _, _ = grid_slice.cell_bounds(5, 5, 2, 2, i)
        rebuilt.paste(cell, (x0, y0))
    assert list(rebuilt.getdata()) == list(img.getdata())

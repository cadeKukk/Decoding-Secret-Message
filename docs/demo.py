"""Run the real grid printer against a local HTML fixture, without a network call."""
import contextlib
import io
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from grid_printer import print_character_grid

fixture = Path(__file__).with_name("example-grid.html").read_bytes()
output = io.StringIO()
with patch("grid_printer.requests.get", return_value=SimpleNamespace(content=fixture, raise_for_status=lambda: None)):
    with contextlib.redirect_stdout(output):
        print_character_grid("https://example.invalid/demo")
expected = Path(__file__).with_name("expected-output.txt").read_text()
assert output.getvalue() == expected, repr(output.getvalue())
print(output.getvalue(), end="")

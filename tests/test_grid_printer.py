"""Tests for grid_printer.py. Run from the repo root: python -m unittest discover tests"""
import contextlib
import functools
import http.server
import io
from pathlib import Path
import sys
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from grid_printer import print_character_grid

DOCS = ROOT / "docs"
EXPECTED_F = (DOCS / "expected-output.txt").read_text(encoding="utf-8")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Serves a folder and sends `Content-type: text/html` with no charset."""

    def log_message(self, *args):
        pass


def serve(folder):
    handler = functools.partial(QuietHandler, directory=str(folder))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def run(url):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        print_character_grid(url)
    return out.getvalue(), err.getvalue()


def table(rows):
    cells = "".join(f"<tr><td>{x}</td><td>{c}</td><td>{y}</td></tr>" for x, c, y in rows)
    return ('<meta charset="utf-8"><table><tr><th>x</th><th>Character</th>'
            f"<th>y</th></tr>{cells}</table>")


class GridPrinterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(__file__).with_name("_served")
        cls.tmp.mkdir(exist_ok=True)
        cls.server = serve(cls.tmp)
        cls.docs_server = serve(DOCS)

    @classmethod
    def tearDownClass(cls):
        for server in (cls.server, cls.docs_server):
            server.shutdown()
            server.server_close()
        for f in cls.tmp.iterdir():
            f.unlink()
        cls.tmp.rmdir()

    def url(self, server, name):
        return f"http://127.0.0.1:{server.server_address[1]}/{name}"

    def page(self, name, rows):
        (self.tmp / name).write_text(table(rows), encoding="utf-8")
        return self.url(self.server, name)

    def test_fixture_over_http_without_charset_header(self):
        out, err = run(self.url(self.docs_server, "example-grid.html"))
        self.assertEqual(out, EXPECTED_F)
        self.assertEqual(err, "")

    def test_blank_character_cell_prints_a_space(self):
        rows = [(0, "A", 0), (1, " ", 0), (2, "&nbsp;", 0), (3, "D", 0)]
        out, _ = run(self.page("blank.html", rows))
        self.assertEqual(out, "A  D\n")

    def test_negative_coordinates_are_skipped(self):
        rows = [(0, "A", 0), (1, "B", 0), (-1, "Z", 0), (0, "Y", -1)]
        out, _ = run(self.page("negative.html", rows))
        self.assertEqual(out, "AB\n")

    def test_highest_y_prints_first(self):
        rows = [(0, "a", 0), (0, "b", 1), (1, "c", 1)]
        out, _ = run(self.page("rows.html", rows))
        self.assertEqual(out, "bc\na \n")

    def test_http_error_is_reported(self):
        out, err = run(self.url(self.server, "missing.html"))
        self.assertEqual(out, "")
        self.assertIn("404", err)


if __name__ == "__main__":
    unittest.main()

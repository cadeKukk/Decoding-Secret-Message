# Decoding a secret message

`grid_printer.py` reads an HTML table of x coordinates, characters, and y coordinates, then prints the character grid. It prints the highest y coordinate first and fills missing positions with spaces.

![Diagram in three steps: a table of x, character and y rows; the same characters placed on a 4 by 3 grid with y = 0 at the bottom; and the printed output, a block letter F](docs/how-it-works.png)

*A diagram, not a screenshot: drawn from [docs/example-grid.html](docs/example-grid.html) and [docs/expected-output.txt](docs/expected-output.txt), the fixture and the output the demo checks.*

## Offline demo

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install requests beautifulsoup4
python docs/demo.py
```

The demo passes a local [HTML table](docs/example-grid.html) through the real parser and checks the output against [expected-output.txt](docs/expected-output.txt). It does not fetch a Google Doc.

```text
█▀▀▀
█▀▀
█
```

The saved text file preserves the trailing spaces used to make each row four characters wide.

## Read a published document

```python
from grid_printer import print_character_grid

print_character_grid("https://docs.google.com/document/d/e/YOUR_DOCUMENT/pub")
```

The first table needs a header row followed by three cells per data row, in the order x, character, y. Use non-negative integer coordinates.

Running `python grid_printer.py` fetches the example URL already in the script. That document is no longer public (Google returns 401 as of November 2026), so the script prints `Error: 401 Client Error: Unauthorized for url: ...` on stderr. Pass your own published URL instead, or use the offline fixture to check the parser.

## How it reads the table

Taken from `grid_printer.py`:

- Only the first `<table>` on the page is read, and its first row is skipped as the header.
- A row is skipped if it doesn't have exactly three cells, if its x or y cell isn't an integer, or if either coordinate is negative.
- The grid runs from 0 to the largest x and from 0 to the largest y. Positions with no row stay as spaces.
- If two rows name the same position, the later row wins.
- The character cell is stripped of surrounding whitespace, `&nbsp;` included. A cell left empty by that prints as a space. A cell with more than one character widens its row: everything to the right of it moves along.
- The page is parsed from its raw bytes, so BeautifulSoup uses the charset the page declares (or detects one) even when the server's `Content-Type` header names none.
- Problems are reported on stderr (an HTTP error such as `Error: 404 Client Error: ...`, `No table found in the document.`, `Table has insufficient rows.`, `No valid character positions found in the document.`), and nothing is printed to stdout. The request times out after 30 seconds.

## Tests

```sh
python -m unittest discover tests
```

The tests serve pages from a local `http.server` (which sends `Content-type: text/html` with no charset) and check the printed grid: the fixture's F, blank character cells, negative coordinates, row order and an HTTP 404.

## Files

| File | What it is |
| --- | --- |
| `grid_printer.py` | The script: `print_character_grid(url)` |
| `docs/demo.py` | Runs the script on the local fixture with the network call patched out, and checks the output |
| `docs/example-grid.html` | The fixture: eight rows that draw a letter F |
| `docs/expected-output.txt` | The exact output for the fixture, trailing spaces included |
| `docs/how-it-works.png` | The diagram above |
| `tests/test_grid_printer.py` | Tests against a local HTTP server, standard library `unittest` only |

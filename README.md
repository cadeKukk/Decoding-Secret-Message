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

## Make your own message

The example document the script was written for is gone, so here is a way to try the whole round trip on your own machine. With the virtual environment from the demo still active, save this in the repository folder as `make_table.py`. It uses only the standard library:

```python
import html
import random

ART = r"""
#   # ###
#   #  #
#####  #
#   #  #
#   # ###
"""

lines = ART.strip("\n").split("\n")
rows = [
    f"<tr><td>{x}</td><td>{html.escape(char)}</td><td>{y}</td></tr>"
    for y, line in enumerate(reversed(lines))
    for x, char in enumerate(line)
    if char != " "
]
random.shuffle(rows)

with open("message.html", "w", encoding="utf-8") as f:
    f.write('<meta charset="utf-8"><table><tr><th>x</th><th>Character</th><th>y</th></tr>')
    f.write("".join(rows) + "</table>")
```

Then write the table, serve the folder and decode it:

```sh
python make_table.py
python -m http.server 8000 --bind 127.0.0.1 &
sleep 1
python -c 'from grid_printer import print_character_grid; print_character_grid("http://127.0.0.1:8000/message.html")'
kill $!
```

The rows are in random order in `message.html`, and the script puts them back:

```text
#   # ###
#   #  #
#####  #
#   #  #
#   # ###
```

The server also logs the request in the same terminal. Change `ART` to draw something else. Spaces are left out of the table, because the script fills any missing position with one.

## Read a published document

```python
from grid_printer import print_character_grid

print_character_grid("https://docs.google.com/document/d/e/YOUR_DOCUMENT/pub")
```

The first table needs a header row followed by three cells per data row, in the order x, character, y. Use non-negative integer coordinates.

Running `python grid_printer.py` fetches the example URL already in the script. That document is no longer public (Google returns 401 as of November 2026), so the script now prints `No table found in the document.` Pass your own published URL instead, or use the offline fixture to check the parser.

## How it reads the table

Taken from `grid_printer.py`:

- Only the first `<table>` on the page is read, and its first row is skipped as the header.
- A row is skipped if it doesn't have exactly three cells, or if its x or y cell isn't an integer.
- The grid runs from 0 to the largest x and from 0 to the largest y. Positions with no row stay as spaces.
- If two rows name the same position, the later row wins.
- The character cell is stripped of surrounding whitespace, `&nbsp;` included. A cell that holds only a space therefore becomes empty, and its row prints one column short: everything to the right of it moves left by one. A cell with more than one character widens its row the same way.
- Coordinates aren't checked for sign. A negative x or y counts back from the end of the row or column (Python list indexing), so x = -1 overwrites the rightmost position. A negative value that reaches past the start of the grid (x = -2 when the largest x is 0) stops the script with `Error: list assignment index out of range` on stderr.
- Problems are reported on stderr (`No table found in the document.`, `Table has insufficient rows.`, `No valid character positions found in the document.`), and nothing is printed to stdout.

## Known issue: block characters from servers that send no charset

The script parses `response.text`. When a server's `Content-Type` header has no charset, requests decodes the page as ISO-8859-1, so characters such as `█` and `▀` come out wrong. Serving the fixture with `python -m http.server` (which sends `Content-type: text/html`) and pointing the script at it shows this in a terminal instead of the F (each `â` is followed by two invisible control characters):

```text
ââââ
âââ 
â   
```

The offline demo isn't affected, because it hands the parser text that is already decoded.

## Files

| File | What it is |
| --- | --- |
| `grid_printer.py` | The script: `print_character_grid(url)` |
| `docs/demo.py` | Runs the script on the local fixture with the network call patched out, and checks the output |
| `docs/example-grid.html` | The fixture: eight rows that draw a letter F |
| `docs/expected-output.txt` | The exact output for the fixture, trailing spaces included |
| `docs/how-it-works.png` | The diagram above |

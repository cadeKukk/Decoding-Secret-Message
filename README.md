# Decoding a secret message

`grid_printer.py` reads an HTML table of x coordinates, characters, and y coordinates, then prints the character grid. It prints the highest y coordinate first and fills missing positions with spaces.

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

Running `python grid_printer.py` fetches the example URL already in the script. That document is no longer public (Google returns 401 as of November 2026), so the script now prints `No table found in the document.` Pass your own published URL instead, or use the offline fixture to check the parser.

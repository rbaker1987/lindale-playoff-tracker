# lindale-playoff-tracker

## Build and check

`gen.py.txt` writes the data files and `genstatic.py.txt` turns them into the page (Python 3.12 or newer). To rebuild and check without leaving any files behind:

    python3 tools/check_build.py          # fails if index.html is out of date or the page has a problem
    python3 tools/check_build.py --write  # rebuild index.html from the scripts

Tests: `python3 -m pytest tests`.

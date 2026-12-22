# lindale-playoff-tracker

## Build and check

`gen.py.txt` writes the data files and `genstatic.py.txt` turns them into the football page, `index.html`; `sports.py.txt` builds the other sports' pages (`boys-basketball.html`, `girls-basketball.html`, `boys-soccer.html`, `girls-soccer.html`, `baseball.html`, `softball.html`, `boys-track.html`, `girls-track.html`, `tennis.html`, `boys-golf.html`, `girls-golf.html`, `boys-powerlifting.html`, `girls-powerlifting.html`, `volleyball.html`, `boys-cross-country.html`, `girls-cross-country.html`) (Python 3.12 or newer). To rebuild and check without leaving any files behind:

    python3 tools/check_build.py          # fails if a page is out of date or has a problem
    python3 tools/check_build.py --write  # rebuild the pages from the scripts

Tests: `python3 -m pytest tests`.

"""The page carries the sports tab bar, with Football as the current tab on index.html.

Football stays at index.html so old links (and #section links like #games or #stats) keep working.
Run from the repo root: python3 -m pytest tests
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def page():
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
        return f.read()


def test_tab_bar_comes_first_with_football_current():
    p = page()
    bar = re.search(r'<nav class="sports" aria-label="Sports">(.*?)</nav>', p)
    assert bar, "no sports tab bar"
    assert p.index('<nav class="sports"') < p.index("<header>")  # above the football page's own header
    tabs = re.findall(r'<a href="([^"]+)"( aria-current="page")?>([^<]+)</a>', bar.group(1))
    assert tabs[0] == ("./", ' aria-current="page"', "Football")
    assert sum(1 for _, cur, _ in tabs if cur) == 1  # exactly one current tab
    assert len({name for _, _, name in tabs}) == len(tabs)  # no sport listed twice


def test_football_sections_keep_their_ids():
    p = page()
    for sid in ("story", "coach", "games", "stats"):
        assert f'id="{sid}"' in p
    assert "<title>Lindale Eagles sports: Football</title>" in p

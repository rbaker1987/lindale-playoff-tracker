"""Tests for tools/check_build.py. Run from the repo root: python3 -m pytest tests"""
import importlib.util
import os
import shutil

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("check_build", os.path.join(ROOT, "tools", "check_build.py"))
cb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cb)

GOOD = """<!DOCTYPE html><html lang="en"><head><style>p{color:red}</style></head><body>
<nav><a href="#a">A</a><a href="#b">B</a></nav>
<section id="a"><p>Para one<p>Para two</section>
<section id="b"><img src="x.png" alt="logo">
<table><thead><tr><th>Team</th><th>Odds</th></tr></thead>
<tbody><tr><td>Lindale</td><td>50%</td></tr><tr><td colspan="2">note</td></tr></tbody></table>
<svg viewBox="0 0 10 10"><circle cx="1" cy="1" r="1"/><line x1="0" y1="0" x2="1" y2="1"/><text>t</text></svg>
<p>None of the games has been played.</p></section>
<script>var x = {a: 1};</script>
</body></html>"""


def test_good_page_has_no_problems():
    assert cb.check_page(GOOD) == []


@pytest.mark.parametrize("change, expect", [
    (('<section id="b">', '<section id="a">'), 'id="a" is used 2 times'),
    (('<a href="#b">', '<a href="#c">'), 'link to "#c" has no matching id'),
    (('alt="logo"', ''), "<img> has no alt text"),
    (("<td>50%</td>", ""), "table row has 1 cells but the header has 2"),
    (("<p>None of the games", "<p>Site: None. The games"), "'None' in the page text"),
    (("Para two", "Odds nan%"), "'nan' in the page text"),
    (("</section>\n<section", "<div></section>\n<section"), "<div> is never closed"),
    (("</nav>", "</nav></span>"), "</span> closes nothing"),
])
def test_page_problems_are_caught(change, expect):
    page = GOOD.replace(*change)
    assert page != GOOD
    problems = cb.check_page(page)
    assert any(expect in p for p in problems), problems


@pytest.mark.skipif(not shutil.which("node"), reason="Node not installed")
def test_inline_script_syntax_is_checked():
    page = GOOD.replace("var x = {a: 1};", "var x = {a: 1;")
    problems = cb.check_page(page, shutil.which("node"))
    assert any("inline script doesn't parse" in p for p in problems)
    assert cb.check_page(GOOD, shutil.which("node")) == []


def test_first_difference_points_at_the_change():
    msg = cb.first_difference("a\nLindale 50%\nz", "a\nLindale 51%\nz")
    assert msg.startswith("line 2, column 10")
    assert "50%" in msg and "51%" in msg
    assert "the committed one 3" in cb.first_difference("a\nb\nc", "a\nb")


def test_build_reports_a_crash(tmp_path, monkeypatch):
    for src, _ in cb.SCRIPTS:
        (tmp_path / src).write_text("raise SystemExit('boom')\n", encoding="utf-8")
    monkeypatch.setattr(cb, "ROOT", str(tmp_path))
    pages, err = cb.build()
    assert pages is None
    assert "gen.py failed" in err and "boom" in err


def test_committed_page_matches_a_fresh_build(capsys):
    # the real generators: about 5 seconds for the 200,000 simulated brackets
    assert cb.main([]) == 0
    out = capsys.readouterr().out
    assert "PASS index.html matches the generators" in out
    assert "PASS boys-basketball.html matches the generators" in out
    assert "PASS girls-basketball.html matches the generators" in out
    assert "PASS girls-soccer.html matches the generators" in out
    assert "PASS baseball.html matches the generators" in out
    assert "PASS softball.html matches the generators" in out
    assert "PASS boys-track.html matches the generators" in out
    assert "PASS girls-track.html matches the generators" in out
    assert "PASS tennis.html matches the generators" in out
    assert "PASS boys-golf.html matches the generators" in out
    assert "PASS girls-golf.html matches the generators" in out
    assert "PASS boys-powerlifting.html matches the generators" in out
    assert "PASS girls-powerlifting.html matches the generators" in out
    assert "PASS volleyball.html matches the generators" in out
    assert "PASS boys-cross-country.html matches the generators" in out
    assert "PASS girls-cross-country.html matches the generators" in out
    assert not os.path.exists(os.path.join(ROOT, "static"))
    assert not os.path.exists(os.path.join(ROOT, "odds.json"))

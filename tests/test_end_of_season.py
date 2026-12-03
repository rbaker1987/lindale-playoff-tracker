"""The page still builds once Lindale's season is over (knocked out, or state champion).

Builds genstatic.py.txt from the made-up sample in tests/fixtures/lindale_out (Lindale loses a
region final to "Sample Tech"; not real data) and checks what the page shows.
Run from the repo root: python3 -m pytest tests
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "lindale_out")
NAMES = ("odds", "path", "games", "results", "season", "history")

pytestmark = pytest.mark.skipif(sys.version_info < (3, 12), reason="genstatic needs Python 3.12 or newer")


def load(name):
    with open(os.path.join(FIXTURE, name + ".json"), encoding="utf-8") as f:
        return json.load(f)["rows"]


def build(tmp_path, **rows):
    """Run genstatic on the fixture (with any rows replaced) and return the page."""
    shutil.copyfile(os.path.join(ROOT, "genstatic.py.txt"), tmp_path / "genstatic.py")
    for name in NAMES:
        data = rows.get(name, load(name))
        (tmp_path / f"{name}.json").write_text(json.dumps({"rows": data, "meta": []}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "genstatic.py"], cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return (tmp_path / "static" / "index.html").read_text(encoding="utf-8")


def visible_text(page):
    page = re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", page))


def assert_page_is_sound(page):
    ids = re.findall(r'\sid="([^"]+)"', page)
    assert len(ids) == len(set(ids)), "duplicate ids"
    for target in re.findall(r'href="#([^"]+)"', page):
        assert target in ids, f"link to #{target} has no target"
    text = visible_text(page)
    for leak in ("None", "nan", "undefined"):
        assert not re.search(rf"\b{leak}\b(?!\s+of\b)", text), leak


def result(rd, region, winner, ws, loser, ls):
    return {"key": f"{rd}-{winner}-{loser}", "round": rd, "region": region, "winner": winner, "loser": loser,
            "score": f"{ws}-{ls}", "favorite": winner, "underdog": loser, "pred_margin": 3.0, "actual_margin": ws - ls,
            "fav_won": 1, "ratings_call": "Favorite won", "lindale_path": 1 if region == "II" else 0}


def test_fixture_has_lindale_knocked_out():
    assert all(r["team"] != "Lindale" for r in load("odds"))
    assert any(r["loser"] == "Lindale" for r in load("results"))


def test_page_builds_and_shows_the_season_is_over_when_lindale_loses(tmp_path):
    page = build(tmp_path)
    assert_page_is_sound(page)
    # the final result and the round reached, in the top box and the intro
    assert ('<span class="lab">Lindale\'s season is over</span><span class="opp">Lost to Sample Tech 35-28</span>' in page)
    assert '<span class="lab">Round reached</span><span class="opp">Region final</span>' in page
    assert "Lindale's season is over: it lost to Sample Tech 35-28 in the region final." in page
    assert "Example Central is the title favorite at 41%." in page
    assert '<a href="#next">Final result</a>' in page and '<a href="#path">Bracket</a>' in page
    # nothing about a next game: the leftover road row and the game-night weather are dropped
    for gone in ("Lindale's next game", "Lindale's road to the title", "Lindale's odds, game by game",
                 "Lindale wins", "Next opponent", 'id="weather"', "Next game</a>", "Road</a>"):
        assert gone not in page, gone
    # the rest stays: bracket, this round's games, results, and the teams still alive
    assert "<h2>Region II bracket</h2>" in page and "Full Region II bracket" in page
    assert "<span>Sample Tech</span>" in page
    assert "Sample Tech 35-28 (upset)" in page
    text = visible_text(page)
    assert re.search(r"Region final\s+II\s+Sample Tech\s+35-28\s+Lindale", text)
    assert "Every team still alive" in page and "Example Central" in text


def test_page_shows_the_title_when_lindale_wins_state(tmp_path):
    odds = [r | {"team": "Lindale"} for r in load("odds")[:1]]
    results = [r for r in load("results") if r["loser"] != "Lindale"]
    results += [result("Region final", "II", "Lindale", 35, "Sample Tech", 28),
                result("State semifinal", "II", "Lindale", 31, "Test Valley", 20),
                result("State final", "II", "Lindale", 42, "Example Central", 35)]
    page = build(tmp_path, odds=odds, results=results)
    assert_page_is_sound(page)
    assert ('<span class="lab">Lindale won the state title</span><span class="opp">Beat Example Central 42-35</span>' in page)
    assert '<span class="lab">Round reached</span><span class="opp">State final</span>' in page
    assert "Lindale won the state title, beating Example Central 42-35 in the state final.</p>" in page
    for gone in ("Lindale's next game", "Lindale's road to the title", "title favorite", 'id="weather"'):
        assert gone not in page, gone


def test_page_builds_before_the_last_score_is_entered(tmp_path):
    results = [r for r in load("results") if r["loser"] != "Lindale"]
    page = build(tmp_path, results=results, path=[])
    assert_page_is_sound(page)
    assert '<span class="lab">Lindale\'s season is over</span><span class="opp">Season over</span>' in page
    assert "Round reached" not in page
    assert "Lindale's season is over. Example Central is the title favorite" in page


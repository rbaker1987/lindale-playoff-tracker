"""The page still builds once Lindale's season is over (knocked out, or state champion).

Builds genstatic.py.txt from the made-up sample in tests/fixtures/lindale_out (Lindale loses a
region final to "Sample Tech"; not real data) and checks what the page shows. Once Lindale is knocked
out the page is a general playoff score tracker with one line about Lindale; a state title keeps the
final result box.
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


def section_order(page):
    """Ids of the page's top-level blocks, in order."""
    return re.findall(r'<(?:section(?: class="[^"]*")?|div class="two") id="([^"]+)"', page)


def test_page_becomes_a_general_score_tracker_when_lindale_loses(tmp_path):
    page = build(tmp_path)
    assert_page_is_sound(page)
    # Lindale gets one line: its final game, round and record, then the title favorite
    intro = ("<p class=\"lab\">Lindale's season is over: it lost to Sample Tech 35-28 in the region final and finished 4-1. "
             "Example Central is the title favorite at 41%. Odds are estimates")
    assert intro in page
    assert page.count("Lindale's season is over") == 1
    # the page leads with the bracket, then this round's games, results, teams still alive and charts
    ids = section_order(page)
    assert ids == ["path", "games", "results", "alive", "charts"]
    assert ('<nav aria-label="Page sections"><a href="#path">Bracket</a><a href="#games">This round</a>'
            '<a href="#results">Results</a><a href="#alive">Teams alive</a><a href="#charts">Charts</a></nav>') in page
    # Lindale-only parts are gone: next game or final result box, weather, key players, odds cards, road, season table
    for gone in ('class="next"', 'id="next"', 'id="weather"', 'id="watch"', "Key players", "What to watch",
                 "Lindale's next game", "Lindale's road to the title", "Lindale's odds, game by game", "Lindale wins",
                 "Next opponent", "Round reached", "Lindale's season</h3>", "Lindale is <b>", "Full Region II bracket"):
        assert gone not in page, gone
    # the bracket: every team still alive in bracket order, one column per round left
    text = visible_text(page)
    assert "<h2>Bracket</h2>" in page
    assert re.search(r"State semifinal\s+Test Valley\s+42%\s+Sample Tech\s+58%\s+Example Central\s+64%\s+Demo Heights\s+36%\s+"
                     r"State final\s+Test Valley\s+18%\s+Sample Tech\s+30%\s+Example Central\s+41%\s+Demo Heights\s+11%", text)
    assert "Region final</div>" not in page  # that round is over
    # scores stay: this round's games and every playoff result
    assert "Sample Tech 35-28 (upset)" in page and "Example Central 41-10" in page
    assert re.search(r"Region final\s+II\s+Sample Tech\s+35-28\s+Lindale", text)
    assert "Every team still alive" in page and "Example Central" in text
    # no bold Lindale rows, and no note saying Lindale's side of the bracket is in bold
    assert not re.search(r'<tr class="me\b', page)
    assert "in bold" not in page


def test_bracket_shows_this_round_while_games_are_left(tmp_path):
    # region finals half played: Lindale out, Example Central through, Regions I and IV still to play
    odds = load("odds")
    extra = [{"team": "Other One", "slot": 3, "record": "10-3", "region": "I", "rating": 55.0, "p_area": 100,
              "p_regional": 100, "p_region": 45, "p_final": 20, "p_title": 5},
             {"team": "Other Four", "slot": 30, "record": "9-4", "region": "IV", "rating": 50.0, "p_area": 100,
              "p_regional": 100, "p_region": 35, "p_final": 10, "p_title": 2}]
    odds = [r | ({"p_region": 55} if r["team"] == "Test Valley" else {"p_region": 65} if r["team"] == "Demo Heights" else {})
            for r in odds] + extra
    page = build(tmp_path, odds=odds)
    assert_page_is_sound(page)
    text = visible_text(page)
    assert re.search(r"Region final\s+Test Valley\s+55%\s+Other One\s+45%\s+Sample Tech\s+100%\s+"
                     r"Example Central\s+100%\s+Demo Heights\s+65%\s+Other Four\s+35%\s+State semifinal", text)
    assert "State final</div>" in page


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
    ids = section_order(page)
    assert ids == ["next", "games", "charts", "results"]
    assert "<h3>Lindale's season</h3>" in page
    assert re.search(r'<tr class="me\b', page)  # Lindale's rows stay bold on a title run
    for gone in ("Lindale's next game", "Lindale's road to the title", "title favorite", 'id="weather"',
                 'id="watch"', "What to watch", 'id="path"', "Every team still alive"):
        assert gone not in page, gone


def test_page_builds_before_the_last_score_is_entered(tmp_path):
    results = [r for r in load("results") if r["loser"] != "Lindale"]
    page = build(tmp_path, results=results, path=[])
    assert_page_is_sound(page)
    assert "<p class=\"lab\">Lindale's season is over. Example Central is the title favorite at 41%." in page
    assert "finished" not in page



def test_page_becomes_a_season_wrap_up_when_lindale_loses_the_state_final(tmp_path):
    # Ralph, Dec 20: once Lindale loses the state final the page is a season wrap-up
    odds = [r for r in load("odds") if r["team"] == "Example Central"]
    results = [r for r in load("results") if r["loser"] != "Lindale"]
    results += [result("Region final", "II", "Lindale", 35, "Sample Tech", 28),
                result("State semifinal", "II", "Lindale", 31, "Test Valley", 20),
                result("State final", "II", "Example Central", 42, "Lindale", 35)]
    season = load("season") + [{"game": 6, "date": "Dec 19", "opponent": "vs. Example Central", "type": "Playoff: state final",
                                "result": "L 35-42", "points_for": 35, "points_against": 42, "margin": -7}]
    page = build(tmp_path, odds=odds, results=results, season=season)
    assert_page_is_sound(page)
    assert section_order(page) == ["story", "coach", "games", "stats"]
    assert "State Finalist" in page and "Game log" in page and "Final season stats" in page
    assert "<details class=\"tb gl\" open" not in page  # every game starts collapsed (Ralph, Dec 20)
    assert "Season final · " in page and "Odds as of" not in page
    for gone in ("title favorite", 'id="path"', "Every team still alive", 'id="weather"', 'id="watch"',
                 "Lindale's next game", "Title odds, top eight teams", 'id="picks"', 'id="charts"',
                 "Ratings vs. results", "Ratings call", "favored by", "chance", "Playoff results, all teams",
                 "Example Central 41-10"):
        assert gone not in page, gone
    assert "injur" not in visible_text(page).lower()

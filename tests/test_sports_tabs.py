"""Every sport page carries the same sports tab bar, with its own tab marked current.

Football stays at index.html so old links (and #section links like #games or #stats) keep working; each
other sport has its own page beside it. Run from the repo root: python3 -m pytest tests
"""
import ast
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = {"Football": ("index.html", "genstatic.py.txt"),
         "Boys basketball": ("boys-basketball.html", "sports.py.txt"),
         "Girls basketball": ("girls-basketball.html", "sports.py.txt"),
         "Boys soccer": ("boys-soccer.html", "sports.py.txt"),
         "Girls soccer": ("girls-soccer.html", "sports.py.txt"),
         "Baseball": ("baseball.html", "sports.py.txt"),
         "Softball": ("softball.html", "sports.py.txt"),
         "Boys track and field": ("boys-track.html", "sports.py.txt"),
         "Girls track and field": ("girls-track.html", "sports.py.txt"),
         "Tennis": ("tennis.html", "sports.py.txt"),
         "Boys golf": ("boys-golf.html", "sports.py.txt"),
         "Girls golf": ("girls-golf.html", "sports.py.txt"),
         "Boys powerlifting": ("boys-powerlifting.html", "sports.py.txt"),
         "Girls powerlifting": ("girls-powerlifting.html", "sports.py.txt"),
         "Volleyball": ("volleyball.html", "sports.py.txt"),
         "Boys cross country": ("boys-cross-country.html", "sports.py.txt"),
         "Girls cross country": ("girls-cross-country.html", "sports.py.txt")}


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return f.read()


def sports_list(script):
    m = re.search(r"^SPORTS=(\[.*?\])$", read(script), re.M | re.S)
    assert m, f"no SPORTS list in {script}"
    return ast.literal_eval(m.group(1))


def tabs(page):
    bar = re.search(r'<nav class="sports" aria-label="Sports">(.*?)</nav>', page)
    assert bar, "no sports tab bar"
    return re.findall(r'<a href="([^"]+)"( aria-current="page")?>([^<]+)</a>', bar.group(1))


def test_every_script_lists_the_same_tabs_and_each_page_exists():
    lists = [sports_list(script) for _, script in PAGES.values()]
    assert all(x == lists[0] for x in lists)
    assert lists[0][0] == ("Football", "./")
    assert [name for name, _ in lists[0]] == list(PAGES)
    for name, href in lists[0][1:]:
        assert href == PAGES[name][0] and os.path.exists(os.path.join(ROOT, href))


@pytest.mark.parametrize("sport", list(PAGES))
def test_tab_bar_comes_first_with_this_sport_current(sport):
    p = read(PAGES[sport][0])
    assert p.index('<nav class="sports"') < p.index("<header>")
    t = tabs(p)
    assert [name for _, _, name in t] == list(PAGES)
    assert [name for _, cur, name in t if cur] == [sport]
    assert f"<title>Lindale Eagles sports: {sport}</title>" in p


def test_football_sections_keep_their_ids():
    p = read("index.html")
    for sid in ("story", "coach", "games", "stats"):
        assert f'id="{sid}"' in p


def test_boys_and_girls_have_separate_tabs():
    names = [name for name, _ in sports_list("genstatic.py.txt")]
    for sport in {n.split(" ", 1)[1] for n in names if n.startswith(("Boys ", "Girls "))}:
        assert names.index(f"Boys {sport}") + 1 == names.index(f"Girls {sport}")  # boys first, side by side


@pytest.mark.parametrize("page", [p for p, script in PAGES.values() if script == "sports.py.txt"])
def test_sport_pages_are_official_info_only(page):
    p = read(page).lower()
    for word in ("predict", "odds", "injur", "win probability", " pick"):
        assert word not in p
    # Ralph, Dec 21: six sections, each with sources; Dec 22: "hide empty sections. Where we do not have data".
    # So each page shows only the sections it has data for, and its section nav lists exactly those.
    shown = re.findall(r'<section id="(\w+)">', p)
    assert set(shown) <= {"next", "results", "standings", "bracket", "rankings", "players", "coach", "history"}
    nav = re.search(r'<nav aria-label="page sections">(.*?)</nav>', p)
    assert (re.findall(r'href="#(\w+)"', nav.group(1)) if nav else []) == shown
    for sid in shown:
        sec = p.split(f'<section id="{sid}">', 1)[1].split("</section>", 1)[0]
        assert "<a href=" in sec  # every shown section cites a source
    for empty in ("go here once", "no head coach is named", "no official player stats", "as records are found"):
        assert empty not in p


@pytest.mark.parametrize("sport", list(PAGES))
def test_tab_bar_folds_into_a_menu_without_a_scroll_bar(sport):
    """Ralph (Dec 21): "nav bar should convert to expandable if it doesnt fit, no scroll bar in nav"."""
    p = read(PAGES[sport][0])
    bar = re.search(r'<nav class="sports" aria-label="Sports">(.*?)</nav><script>(.*?)</script>', p, re.S)
    assert bar, "the tab bar's menu script should follow it"
    assert f'<button type="button" class="more" aria-expanded="false">Sports: {sport}</button>' in bar.group(1)
    css = re.search(r"nav\.sports\{[^}]*\}", p).group(0)
    assert "overflow-x" not in css and "flex-wrap:wrap" in css
    assert "nav.sports.fold" in p and "scrollWidth" in bar.group(2)


def test_standings_and_bracket_show_only_where_data_exists():
    """Ralph (Dec 22): "Where available show district standings and playoff bracket"."""
    vb = read("volleyball.html")
    assert '<section id="standings">' in vb and '<section id="bracket">' in vb
    assert '<tr class="us"><td data-label="Team">Lindale</td><td data-label="District">12-0</td>' in vb
    assert vb.count('data-label="Team"') == 7  # every District 15-4A school
    assert '<section id="standings">' in read("girls-basketball.html")
    assert '<section id="bracket">' in read("tennis.html")
    for page in ("boys-basketball.html", "boys-soccer.html", "baseball.html", "softball.html"):
        p = read(page)
        assert '<section id="standings">' not in p and '<section id="bracket">' not in p
    assert '<section id="standings">' not in read("index.html")


def test_a_page_checked_later_shows_its_own_date_only_where_it_was_checked():
    """A page's optional updated date sets its stamp, record line and Coming up sources; other sections keep
    the date they were last checked, and pages without one keep the shared date."""
    updated = re.search(r"^UPDATED='([^']+)'$", read("sports.py.txt"), re.M).group(1)
    for page in ("boys-basketball.html", "girls-basketball.html"):
        p = read(page)
        stamp = re.search(r'<div class="stamp">Updated ([^<]+)</div>', p).group(1)
        assert stamp != updated
        assert f"(as of {stamp})." in p
        nxt = re.search(r'<section id="next">.*?</section>', p, re.S).group(0)
        assert f"(checked {stamp})." in nxt
        coach = re.search(r'<section id="coach">.*?</section>', p, re.S).group(0)
        assert f"(checked {updated})." in coach
    assert f'<div class="stamp">Updated {updated}</div>' in read("tennis.html")

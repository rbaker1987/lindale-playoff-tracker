"""The next-game box when Lindale's next opponent isn't decided yet.

Runs gen.py.txt for today's data, then genstatic.py.txt on its path rows, once with one possible
opponent for Lindale's next round and once with two made-up ones ("Alpha" and "Beta"; not real data).
With two, the box names both ("Alpha or Beta") and gives Lindale's overall chance for that round.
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
NAMES = ("odds", "path", "games", "results", "season", "history")

pytestmark = pytest.mark.skipif(sys.version_info < (3, 12), reason="genstatic needs Python 3.12 or newer")


@pytest.fixture(scope="module")
def data(tmp_path_factory):
    d = tmp_path_factory.mktemp("gen")
    shutil.copyfile(os.path.join(ROOT, "gen.py.txt"), d / "gen.py")
    r = subprocess.run([sys.executable, "-I", "gen.py"], cwd=d, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    rows = {n: json.loads((d / f"{n}.json").read_text(encoding="utf-8"))["rows"] for n in NAMES}
    if not rows["path"]:
        pytest.skip("Lindale has no game left, so there is no next-game box")
    return rows


def build(tmp_path, rows):
    shutil.copyfile(os.path.join(ROOT, "genstatic.py.txt"), tmp_path / "genstatic.py")
    for n in NAMES:
        (tmp_path / f"{n}.json").write_text(json.dumps({"rows": rows[n], "meta": []}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "genstatic.py"], cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return (tmp_path / "static" / "index.html").read_text(encoding="utf-8")


def next_box(page):
    box = re.search(r'<section class="next" id="next">(.*?)</section>', page, re.S).group(1)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", box)).split())


def next_opponent(page):
    """The opponent name the next-game box shows."""
    return html.unescape(re.search(r'<section class="next" id="next">.*?<span class="opp">(.*?)</span>', page, re.S).group(1))


def with_next_round(rows, opponents):
    """Copy of the data whose next round has these (name, share, win chance) opponents."""
    first = rows["path"][0]
    nxt = [dict(first, key=f"{first['key']}-{n}", opponent=n, opp_share=s, win_prob=w) for n, s, w in opponents]
    later = [r for r in rows["path"] if r["round"] != first["round"]]
    return dict(rows, path=nxt + later)


def test_one_possible_opponent_is_named_alone(tmp_path, data):
    page = build(tmp_path, with_next_round(data, [("Alpha", 100, 60)]))
    box = next_box(page)
    assert next_opponent(page) == "Alpha"
    assert "60% Lindale's chance to win" in box


def test_undecided_opponent_names_each_and_weights_the_chance(tmp_path, data):
    page = build(tmp_path, with_next_round(data, [("Alpha", 75, 20), ("Beta", 25, 80)]))
    box = next_box(page)
    assert next_opponent(page) == "Alpha or Beta"
    assert "35% Lindale's chance to win" in box  # 0.75 x 20 + 0.25 x 80

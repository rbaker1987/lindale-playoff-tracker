#!/usr/bin/env python3
"""Check that the pages (index.html and each sport's page) build cleanly from the generator scripts.

Usage (from the repo root, Python 3.12 or newer):
    python3 tools/check_build.py            # rebuild in a temp folder and check
    python3 tools/check_build.py --write    # same, then copy the fresh build over the pages

What it does:
  1. Runs gen.py.txt, genstatic.py.txt and sports.py.txt in a temporary folder (so no JSON or
     static/ files land in the repo) and reports any crash with its traceback.
  2. Compares each fresh page with the committed copy. A difference means
     one of the scripts was edited without rebuilding, or a page was edited
     by hand (and the next rebuild would undo that edit).
  3. Checks the built page: every tag closes, ids are unique, each "#..." link has
     a target, images have alt text, every table row has one cell per column,
     no "None", "nan" or "undefined" leaked into the visible text, and the inline
     script parses (with `node --check`, when Node is installed).
Standard library only. Exit code 0 means everything passed.
"""
import argparse
import collections
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = (("gen.py.txt", "gen.py"), ("genstatic.py.txt", "genstatic.py"), ("sports.py.txt", "sports.py"))
# pages the scripts write to static/, each checked against the committed copy in the repo root
PAGES = ("index.html", "boys-basketball.html", "girls-basketball.html", "boys-soccer.html", "girls-soccer.html", "baseball.html", "softball.html",
         "boys-track.html", "girls-track.html", "tennis.html",
         "boys-golf.html", "girls-golf.html",
         "boys-powerlifting.html", "girls-powerlifting.html", "volleyball.html",
         "boys-cross-country.html", "girls-cross-country.html")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# end tags HTML lets you leave out; closing a parent closes these too
OPTIONAL_END = {"p", "li", "td", "th", "tr", "thead", "tbody", "option", "dt", "dd"}
LEAKS = re.compile(r"\b(None|nan|NaN|undefined)\b")


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.problems, self.ids, self.anchors, self.scripts, self.text = [], [], [], [], []
        self.stack, self.tables = [], []
        self._skip = None  # inside <script> or <style>
        self._row = None

    def where(self):
        return f"line {self.getpos()[0]}"

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append((a["id"], self.where()))
        if tag == "a" and (a.get("href") or "").startswith("#"):
            self.anchors.append((a["href"][1:], self.where()))
        if tag == "img" and "alt" not in a:
            self.problems.append(f"{self.where()}: <img> has no alt text")
        if tag in ("script", "style"):
            self._skip = tag
            if tag == "script" and "src" not in a:
                self.scripts.append([self.getpos()[0], ""])
        if tag == "table":
            self.tables.append({"head": None, "rows": [], "line": self.getpos()[0], "section": None})
        elif self.tables and tag in ("thead", "tbody"):
            self.tables[-1]["section"] = tag
        elif self.tables and tag == "tr":
            self._row = [0, self.getpos()[0]]
        elif self.tables and tag in ("td", "th") and self._row is not None:
            self._row[0] += int(a.get("colspan") or 1)
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1][0] == tag:
            self.stack.pop()  # <circle ... /> in inline SVG

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip = None
        if tag == "tr" and self.tables and self._row is not None:
            t = self.tables[-1]
            if t["section"] == "thead" and t["head"] is None:
                t["head"] = self._row[0]
            else:
                t["rows"].append(tuple(self._row))
            self._row = None
        if tag == "table" and self.tables:
            self.check_table(self.tables.pop())
        if tag in VOID:
            return
        open_tags = [t for t, _ in self.stack]
        if tag not in open_tags:
            self.problems.append(f"{self.where()}: </{tag}> closes nothing")
            return
        while self.stack[-1][0] != tag:
            t, line = self.stack.pop()
            if t not in OPTIONAL_END:
                self.problems.append(f"line {line}: <{t}> is never closed (</{tag}> at {self.where()})")
        self.stack.pop()

    def handle_data(self, data):
        if self._skip == "script" and self.scripts:
            self.scripts[-1][1] += data
        elif not self._skip:
            self.text.append((self.getpos()[0], data))

    def check_table(self, t):
        if t["head"] is None:
            return
        for cells, line in t["rows"]:
            if cells != t["head"]:
                self.problems.append(f"line {line}: table row has {cells} cells but the header has {t['head']}")

    def close(self):
        super().close()
        for t, line in self.stack:
            if t not in OPTIONAL_END | {"html", "body", "head"}:
                self.problems.append(f"line {line}: <{t}> is never closed")


def check_page(page, node=None):
    """Problems found in the built page's HTML, as a list of strings."""
    p = PageParser()
    p.feed(page)
    p.close()
    problems = list(p.problems)
    for k, v in collections.Counter(i for i, _ in p.ids).items():
        if v > 1:
            problems.append(f'id="{k}" is used {v} times')
    known = {i for i, _ in p.ids}
    for target, where in p.anchors:
        if target and target not in known:
            problems.append(f'{where}: link to "#{target}" has no matching id')
    for line, data in p.text:
        for m in LEAKS.finditer(data):
            # "None of the four ..." in a sentence is fine; a bare value is not
            if m.group(1) == "None" and re.match(r"None\s+of\b", data[m.start():]):
                continue
            problems.append(f"line {line}: {m.group(1)!r} in the page text: ...{data[max(0, m.start() - 40):m.end() + 40].strip()}...")
    if node:
        for line, code in p.scripts:
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
                f.write(code)
            try:
                r = subprocess.run([node, "--check", f.name], capture_output=True, text=True)
                if r.returncode:
                    problems.append(f"line {line}: inline script doesn't parse: {r.stderr.strip().splitlines()[-1]}")
            finally:
                os.unlink(f.name)
    return problems


def build(python=sys.executable):
    """Run the generators in a temp folder. Returns ({page name: html} or None, error text)."""
    with tempfile.TemporaryDirectory(prefix="lpt-build-") as tmp:
        for src, dst in SCRIPTS:
            shutil.copyfile(os.path.join(ROOT, src), os.path.join(tmp, dst))
        for _, dst in SCRIPTS:
            r = subprocess.run([python, "-I", dst], cwd=tmp, capture_output=True, text=True)
            if r.returncode:
                return None, f"{dst} failed:\n{r.stderr.strip()}"
        pages = {}
        for name in PAGES:
            with open(os.path.join(tmp, "static", name), encoding="utf-8") as f:
                pages[name] = f.read()
        return pages, ""


def first_difference(a, b):
    al, bl = a.splitlines(), b.splitlines()
    for n, (x, y) in enumerate(zip(al, bl), 1):
        if x != y:
            i = next(k for k in range(min(len(x), len(y)) + 1) if k == min(len(x), len(y)) or x[k] != y[k])
            return f"line {n}, column {i + 1}: committed ...{x[max(0, i - 30):i + 50]}... vs built ...{y[max(0, i - 30):i + 50]}..."
    return f"the built page has {len(bl)} lines, the committed one {len(al)}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="copy the fresh build over the committed pages")
    ap.add_argument("--python", default=sys.executable, help="Python 3.12+ used to run the generators")
    args = ap.parse_args(argv)

    errors = []
    pages, err = build(args.python)
    if pages is None:
        print("FAIL build:\n" + err)
        return 1
    print("PASS build: " + ", ".join(f"{name} {len(page):,} characters" for name, page in pages.items()))

    node = shutil.which("node")
    for name, built in pages.items():
        path = os.path.join(ROOT, name)
        committed = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                committed = f.read()
        if args.write and built != committed:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(built)
            committed = built
            print(f"wrote {name}")
        if built == committed:
            print(f"PASS {name} matches the generators")
        elif committed is None:
            errors.append(f"{name} is missing (run with --write to create it)")
        else:
            errors.append(f"{name} doesn't match a fresh build (run with --write to update it): "
                          + first_difference(committed, built))
        problems = [f"{name}: {p}" for p in check_page(built, node)]
        errors += problems
        print(("PASS" if not problems else "FAIL") + f" {name} page checks" + ("" if node else " (Node not found, inline script not checked)"))

    for x in errors:
        print("ERROR", x)
    print("FAIL" if errors else "PASS")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

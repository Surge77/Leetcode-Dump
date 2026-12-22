"""Stage the repo's Markdown into site_src/ for the Zensical site (it cannot build from the repo root).

    python tools/site/build_site.py                      # writes site_src/ and zensical.site.toml (gitignored)
    zensical build --clean -f zensical.site.toml         # writes site/ (gitignored)

What staging changes, so the same Markdown reads well on GitHub and on the site:
* README.md becomes index.md (the home page); folder READMEs stay README.md (section index pages).
* A note's difficulty is added to its tags (SQL notes also get `sql`), so the tag list can filter by them.
* Links to files the site does not contain (code, JSON, LICENSE, folders) point at GitHub instead.
* Notes get a chip header, warning boxes and literal problem numbers in lists (page_transforms.py); SQL notes get
  engine tabs and real example tables (sql_page.py); assets/ is copied in for the styles they use.
* zensical.site.toml is zensical.toml plus a nav in numeric and learning order (nav.py).
* A Today page with the drill's picks for the day is added (today_page.py); it exists only on the site.
* A Practice page trains spotting the pattern a problem needs, and has the "which algorithm?" flowchart and a
  constraints calculator (practice_page.py, practice_data.py); site only. (The Metro map it replaced is kept
  on the archive/metro-map branch.)
* Notes whose solution has arrays, a linked list or a lo/hi pair to draw get a pointer animation under their
  Dry Run heading (trace_page.py, recorded by trace_run.py), with a quiz mode (trace_quiz.py); a note with
  nothing to draw still gets the player, code and variables only, when its run makes a quiz.
* Notes whose brute force or optimized solution recurses get a call tree under Dry Run too (tree_page.py,
  recorded by tree_run.py).
* Notes listed in tools/bug_replay.json get a bug replay at the end of Bugs to Watch: the correct code next to a
  copy with one bug, stepped together to where they split (bug_page.py, bug_run.py).
* Every page gets a description for search engines and link previews, and its solutions, tables and personal
  sections stay out of the site's search index (page_meta.py); tools/site/theme/ holds the template overrides.
* Notes whose brute force and optimized solutions both run on that input get "Brute force vs optimized" at the
  end of their Approach Ladder: steps on the input, and time as n doubles (race_page.py, race_run.py,
  race_pool.py).
"""
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote

import bug_page
import nav
import page_meta
import page_transforms
import practice_page
import race_page
import race_pool
import sql_page
import study_pages
import today_page
import trace_page
import tree_page

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "site_src"
ASSETS = Path(__file__).resolve().parent / "assets"
IMAGES = Path("tools/site/assets/images")
GITHUB = "https://github.com/Surge77/Leetcode-Dump"
SKIP_TOP = {"tools", "LeetcodeTemplates", ".github", ".githooks", ".git", ".idea", ".claude", ".vscode", "practice", "exports", "site",
            "site_src"}
SKIP_NAMES = {"CLAUDE.md", "CLAUDE.local.md"}
LINK_RE = re.compile(r"(\]\()(?!https?://|#|mailto:)([^()\s]*?(?:\([^()\s]*\)[^()\s]*?)*)(#[^)\s]*)?(\))")
TAGS_RE = re.compile(r"\A(---\ndifficulty: (\w+)\ntags: \[)([^\]]*)(\]\n---\n)")
UNTAGGED_RE = re.compile(r"\A(---\ndifficulty: (\w+)\n)((?:(?!tags:).*\n)*?---\n)")


def sources(repo=REPO):
    return sorted(p for p in repo.rglob("*.md")
                  if p.relative_to(repo).parts[0] not in SKIP_TOP and p.name not in SKIP_NAMES
                  and "archive" not in p.relative_to(repo).parts)


def staged_name(rel):
    return Path("index.md") if rel == Path("README.md") else rel


def rewrite_links(text, rel, staged, repo=REPO):
    """Keep links between staged pages and to the site's own images relative; send everything else to GitHub."""
    def repl(m):
        target = m.group(2)
        if not target:
            return m.group(0)
        resolved = (repo / rel.parent / unquote(target)).resolve()
        try:
            in_repo = resolved.relative_to(repo)
        except ValueError:
            return m.group(0)
        if in_repo in staged:
            # Links written for GitHub's old emoji-heading anchors ("#-title") still resolve on the site.
            anchor = "#" + m.group(3)[2:] if (m.group(3) or "").startswith("#-") else m.group(3) or ""
            new = target
            if in_repo == Path("README.md"):
                new = Path(*[".."] * len(rel.parent.parts), "index.md").as_posix() if rel.parent.parts else "index.md"
            return f"{m.group(1)}{new}{anchor}{m.group(4)}"
        if in_repo.is_relative_to(IMAGES):  # stage() copies assets/ to the site's root
            image = Path(*[".."] * len(rel.parent.parts), in_repo.relative_to(IMAGES.parent)).as_posix()
            return f"{m.group(1)}{image}{m.group(4)}"
        kind = "tree" if resolved.is_dir() else "blob"
        return f"{m.group(1)}{GITHUB}/{kind}/master/{in_repo.as_posix()}{m.group(3) or ''}{m.group(4)}"

    return LINK_RE.sub(repl, text)


def add_difficulty_tag(text, extra=()):
    """Append the difficulty (and `extra` tags) to the front matter's tags, adding a tags line if it has none."""
    def repl(m):
        tags = [t.strip() for t in m.group(3).split(",") if t.strip()]
        return f"{m.group(1)}{', '.join(tags + list(extra) + [m.group(2).lower()])}{m.group(4)}"

    if TAGS_RE.match(text):
        return TAGS_RE.sub(repl, text, count=1)
    return UNTAGGED_RE.sub(lambda m: f"{m.group(1)}tags: [{', '.join(list(extra) + [m.group(2).lower()])}]\n{m.group(3)}",
                           text, count=1)


SOLVED_RE = re.compile(r"^(\*\*Status:\*\* +)Solved(?=[ \t]*$)", re.M)  # model.parse() also allows spaces around it
GENERATED_PAGES = {"INDEX.md", "SHEETS.md", "TAGS.md", "COMPANIES.md"}


def recheck_pages(repo=REPO):
    """Pages of the notes marked Solved before the drill existed that no logged review has confirmed yet."""
    from notebook import model
    from notebook.render import progress
    return {n.path.relative_to(repo) for n in model.load_notes()[0] if progress(n) == "recheck"}


def pattern_cards():
    """[(title, link, notes, solved)] per pattern folder in learning order, then SQL_Problems, for the home page."""
    from notebook import model, sql_problems
    from notebook.render import progress
    notes, _ = model.load_notes()
    out = []
    for folder, info in model.taxonomy()["folders"].items():
        mine = [n for n in notes if n.folder == folder]
        if mine:
            out.append((info["title"], f"{folder}/README.md", len(mine),
                        sum(progress(n) == "solved" for n in mine)))
    sql, _ = sql_problems.load()
    if sql:
        out.append(("SQL Problems", "SQL_Problems/README.md", len(sql), sum(n.status == "solved" for n in sql)))
    return out


def render(text, rel, staged, repo=REPO, cards=(), trace=None, race=None, calls=None, bugs=None,
           recheck=False):
    """A page's Markdown as the site shows it; `trace` is the note's pointer animation, `race` its brute force
    vs optimized measurements, `calls` its call tree and `bugs` its bug replays, if it has them. `recheck` shows a
    note's "Solved" as "Re-check" (recheck_pages)."""
    if recheck:
        text = SOLVED_RE.sub(r"\1Re-check", text, count=1)
    codes = race_page.solution_codes(text)  # before the solutions become tabs
    about = page_meta.describe(text)
    text = rewrite_links(text, rel, staged, repo)
    if sql_page.is_sql_note(rel):
        text = page_transforms.transform(sql_page.transform(add_difficulty_tag(text, ["sql"])))
    else:
        text = page_transforms.transform(add_difficulty_tag(text))
    text = tree_page.inject(study_pages.code_annotations(study_pages.solution_tabs(text)), calls)
    text = trace_page.label_written(trace_page.inject(text, trace))  # under the heading, so above the call tree
    text = bug_page.inject(race_page.inject(text, race, codes), bugs)
    if rel == Path("README.md"):
        text = study_pages.dashboard(text, list(cards))
    if not (rel.parent == Path(".") and rel.name in GENERATED_PAGES):
        text = study_pages.edit_link(text, rel)
    text = page_meta.trim_search(text, tables=rel.name in GENERATED_PAGES | {"README.md"})
    return page_meta.add_front_matter(study_pages.glossary(text), description=about)


def stage(repo=REPO, out=OUT):
    if out.exists():
        shutil.rmtree(out)
    files = sources(repo)
    staged = {p.relative_to(repo) for p in files}
    cards = pattern_cards() if repo == REPO else []
    recheck = recheck_pages(repo) if repo == REPO else set()
    traces = trace_page.all_traces(repo) if repo == REPO else {}
    trees = tree_page.all_trees(repo, json.loads(trace_page.EXAMPLES.read_text(encoding="utf-8"))) \
        if repo == REPO else {}
    bugs = bug_page.all_bugs(repo, json.loads(trace_page.EXAMPLES.read_text(encoding="utf-8"))) \
        if repo == REPO else {}
    races = race_pool.all_races(repo) if repo == REPO else {}
    for path in files:
        rel = path.relative_to(repo)
        text = render(path.read_text(encoding="utf-8").replace("\r\n", "\n"), rel, staged, repo, cards,
                      traces.get(rel), races.get(rel), trees.get(rel), bugs.get(rel), rel in recheck)
        dest = out / staged_name(rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8", newline="\n")
    shutil.copytree(ASSETS, out, dirs_exist_ok=True)
    return len(files)


def main():
    count = stage()
    today_page.write(OUT)
    practice_page.write(OUT)
    config = nav.write_config(OUT, REPO)
    print(f"staged {count} pages into {OUT.relative_to(REPO)}/; now run `zensical build --clean -f {config.name}`")
    return 0


if __name__ == "__main__":
    sys.exit(main())

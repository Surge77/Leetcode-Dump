"""The site's navigation and bundled assets, written into the generated config zensical.site.toml by build_site.py.

Left alone, the theme lists pages by file name as text (176, 177, 178, 1789, 180, ...). This orders them:
* the home page first, then the Today page and the Practice page, then the generated reference pages (INDEX,
  SHEETS, TAGS, COMPANIES);
* the pattern folders in tools/taxonomy.json's learning order, then the other folders (EXTRA_FOLDERS first);
* inside a folder its README (the section page) first, then pages in natural order (2 < 10 < 176 < 1789),
  then subfolders; SQL_Problems is grouped by the sections of tools/sql_plan.json, in the study plan's order;
* the repository's own pages (CONTRIBUTING, SECURITY, ...) last.

The scripts and stylesheets zensical.toml lists are joined, in its order, into one file each (bundle): a page then
makes 2 requests for them instead of 20.
"""
import json
import re
import tomllib

REFERENCE_PAGES = ("INDEX.md", "SHEETS.md", "TAGS.md", "COMPANIES.md")
EXTRA_FOLDERS = ("DP_Classics", "GFG_Classics", "SQL_Problems", "Interview_Prep", "Infosys_SP_DSE")
CONFIG_NAME = "zensical.site.toml"
BUNDLES = {"extra_css": "stylesheets/site.css", "extra_javascript": "javascripts/site.js"}


def natural_key(name):
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", name)]


def title(folder):
    text = folder.replace("_", " ")
    return text[:1].upper() + text[1:]


def page_order(path):
    return (path.name != "README.md", natural_key(path.stem))


def has_pages(folder):
    return any(folder.rglob("*.md"))


def sql_sections(folder, out, repo):
    """SQL_Problems notes grouped by the study plan's sections; notes the plan does not list come last."""
    plan = json.loads((repo / "tools" / "sql_plan.json").read_text(encoding="utf-8"))
    notes = {int(p.name.split(".", 1)[0]): p for p in folder.glob("*.md") if re.match(r"\d+\.", p.name)}
    entries = []
    for section in plan["sections"]:
        pages = [notes.pop(p["number"]).relative_to(out).as_posix() for p in section["problems"] if p["number"] in notes]
        if pages:
            entries.append({section["name"]: pages})
    leftover = sorted(notes.values(), key=page_order)
    return entries + [p.relative_to(out).as_posix() for p in leftover]


def folder_nav(folder, out, repo):
    pages = [p for p in folder.glob("*.md") if folder.name != "SQL_Problems" or p.name == "README.md"]
    entries: list = [p.relative_to(out).as_posix() for p in sorted(pages, key=page_order)]
    if folder.name == "SQL_Problems" and folder.parent == out:
        entries += sql_sections(folder, out, repo)
    for sub in sorted((d for d in folder.iterdir() if d.is_dir() and has_pages(d)), key=lambda d: natural_key(d.name)):
        entries.append({title(sub.name): folder_nav(sub, out, repo)})
    return entries


def build_nav(out, repo):
    """The nav for the staged pages in `out`; every staged page appears exactly once."""
    taxonomy = json.loads((repo / "tools" / "taxonomy.json").read_text(encoding="utf-8"))
    order = list(taxonomy["folders"]) + [f for f in EXTRA_FOLDERS if f not in taxonomy["folders"]]
    folders = {d.name: d for d in out.iterdir() if d.is_dir() and has_pages(d)}
    named = [folders.pop(name) for name in order if name in folders]
    rest = sorted(folders.values(), key=lambda d: natural_key(d.name))
    root = {p.name: p for p in out.glob("*.md")}
    nav: list = [name for name in ("index.md", "today.md", "practice.md") + REFERENCE_PAGES if root.pop(name, None)]
    nav += [{title(d.name): folder_nav(d, out, repo)} for d in named + rest]
    return nav + sorted(root, key=natural_key)


def toml_value(value):
    """TOML for nav values: strings, arrays and one-key tables (inline tables stay on one line, as TOML 1.0 wants)."""
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(v) for v in value) + "]"
    return "{ " + ", ".join(f"{json.dumps(k, ensure_ascii=False)} = {toml_value(v)}" for k, v in value.items()) + " }"


def bundle(base, out):
    """`base` (zensical.toml's text) with each list in BUNDLES replaced by one joined file, written into `out`."""
    project = tomllib.loads(base)["project"]
    for key, target in BUNDLES.items():
        names = project.get(key, [])
        parts = [out / name for name in names]
        if not names or not all(p.is_file() for p in parts):
            continue
        text = "\n".join(p.read_text(encoding="utf-8").rstrip("\n") for p in parts) + "\n"
        (out / target).write_text(text, encoding="utf-8", newline="\n")
        for part in parts:
            part.unlink()
        base = re.sub(rf"^{key} = \[[^\]]*\]", f'{key} = ["{target}"]', base, count=1, flags=re.M)
    return base


def write_config(out, repo):
    """zensical.toml plus the generated nav and bundled assets, as zensical.site.toml next to it (gitignored)."""
    base = bundle((repo / "zensical.toml").read_text(encoding="utf-8"), out)
    if "\n[project]\n" not in base:
        raise ValueError("zensical.toml has no [project] table")
    nav = "nav = [\n" + "".join(f"  {toml_value(entry)},\n" for entry in build_nav(out, repo)) + "]\n"
    config = repo / CONFIG_NAME
    config.write_text(base.replace("\n[project]\n", f"\n[project]\n# Generated by tools/site/nav.py.\n{nav}", 1),
                      encoding="utf-8", newline="\n")
    return config


def nav_pages(nav):
    """Every page path in a nav, depth first."""
    for entry in nav:
        if isinstance(entry, str):
            yield entry
        else:
            for value in entry.values():
                yield from nav_pages(value)


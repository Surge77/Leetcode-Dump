"""Concept notes: the CS-fundamentals pages in Interview_Prep/<Subject>/.

A concept note is `Interview_Prep/<Subject>/NN_Topic.md` (or `System_Design/case_studies/<Name>.md`) laid out
like LeetcodeTemplates/ConceptTemplate.md: a title, one `**Subject:** ... · **Status:** ... · **Asked by:** ...`
line, then the sections in HEADINGS, in order. `Stub` notes may hold placeholders; `Draft` and `Reviewed` notes
may not, and need at least MIN_QUESTIONS `### Q:` headings and real sources. Each subject's README.md lists every
note with the same status the note declares. build_index.py runs concept_errors() in both of its modes.

File names use an underscore after the number (`03_Normalization.md`), never a dot: `<digits>.` is how the
harness and the link fixer recognise LeetCode notes.
"""
import re
from pathlib import Path

from notebook.model import EMOJI_RE, REPO

PREP_DIR = "Interview_Prep"
SUBJECTS = ("DBMS", "SQL", "OOP", "OS", "Computer_Networks", "System_Design", "Java", "LLD", "GenAI",
            "Software_Engineering", "Web")
HEADINGS = ("One-Minute Answer", "Core Idea", "Details", "Interview Questions", "Gotchas", "Where I Used It",
            "Related", "Sources")
STATUSES = ("Stub", "Draft", "Reviewed")
ASKED_BY = ("service", "product", "both")
MIN_QUESTIONS = 3
PLACEHOLDERS = ("Not written yet.", "Not answered yet.")

META_RE = re.compile(r"^\*\*Subject:\*\* (.+) · \*\*Status:\*\* (\w+) · \*\*Asked by:\*\* (\w+)$", re.M)
QUESTION_RE = re.compile(r"^### Q: \S", re.M)
TOPIC_RE = re.compile(r"^\d\d_\w+\.md$")
ROW_RE = re.compile(r"\]\(([^)#\s]+\.md)\)\s*\|\s*(\w+)\s*\|")
H2_RE = re.compile(r"^## (.+)$", re.M)


def concept_paths(repo=REPO):
    """Every concept note, subject by subject, case studies after the topics."""
    out = []
    for subject in SUBJECTS:
        folder = Path(repo) / PREP_DIR / subject
        out += sorted(p for p in folder.glob("*.md") if TOPIC_RE.match(p.name))
        out += sorted((folder / "case_studies").glob("*.md"))
    return out


def sections(text):
    """{heading: body} for every `## heading`, in order."""
    parts = H2_RE.split(text)
    return {name.strip(): body.strip("\n") for name, body in zip(parts[1::2], parts[2::2])}


def meta(text):
    """(subject, status, asked by) from the metadata line, or None."""
    match = META_RE.search(text)
    return match.groups() if match else None


def note_errors(rel, text):
    """Format errors for one concept note; `rel` names it in the messages."""
    text = text.replace("\r\n", "\n")
    errors = []
    if not text.startswith("# "):
        errors.append(f"{rel}: must start with a '# Title' line")
    fields = meta(text)
    if fields is None:
        errors.append(f"{rel}: needs the line '**Subject:** <subject> · **Status:** <status> · **Asked by:** <who>'")
        status = None
    else:
        _, status, asked = fields
        if status not in STATUSES:
            errors.append(f"{rel}: status {status!r} is not one of {STATUSES}")
        if asked not in ASKED_BY:
            errors.append(f"{rel}: 'Asked by' {asked!r} is not one of {ASKED_BY}")
    body = sections(text)
    present = [h for h in body if h in HEADINGS]
    missing = [h for h in HEADINGS if h not in body]
    if missing:
        errors.append(f"{rel}: missing section(s) {', '.join(missing)}")
    elif present != list(HEADINGS):
        errors.append(f"{rel}: sections must come in the order {', '.join(HEADINGS)}")
    if EMOJI_RE.search(text):
        errors.append(f"{rel}: no emoji in notes")
    if status in ("Draft", "Reviewed"):
        questions = len(QUESTION_RE.findall(body.get("Interview Questions", "")))
        if questions < MIN_QUESTIONS:
            errors.append(f"{rel}: a {status} note needs at least {MIN_QUESTIONS} '### Q:' questions, has {questions}")
        if any(p in text for p in PLACEHOLDERS):
            errors.append(f"{rel}: a {status} note still has placeholder text ({' / '.join(PLACEHOLDERS)})")
    return errors


def readme_errors(folder, statuses, repo=REPO):
    """The subject README must list every note in `statuses` ({path: status}) with that status, and nothing else."""
    readme = folder / "README.md"
    rel = readme.relative_to(repo).as_posix()
    if not readme.exists():
        return [f"{rel}: missing"]
    rows = dict(ROW_RE.findall(readme.read_text(encoding="utf-8")))
    errors = []
    for path, status in statuses.items():
        link = path.relative_to(folder).as_posix()
        if link not in rows:
            errors.append(f"{rel}: does not list {link}")
        elif rows[link] != status:
            errors.append(f"{rel}: lists {link} as {rows[link]}, the note says {status}")
    for link in rows:
        if not (folder / link).exists():
            errors.append(f"{rel}: lists {link}, which does not exist")
    return errors


def concept_errors(repo=REPO):
    """Every format error across the concept notes and their subject READMEs."""
    repo = Path(repo)
    errors, by_folder = [], {}
    for path in concept_paths(repo):
        text = path.read_text(encoding="utf-8")
        errors += note_errors(path.relative_to(repo).as_posix(), text)
        fields = meta(text)
        subject_dir = path.parent.parent if path.parent.name == "case_studies" else path.parent
        by_folder.setdefault(subject_dir, {})[path] = fields[1] if fields else "?"
    for subject in SUBJECTS:
        folder = repo / PREP_DIR / subject
        if folder.exists():
            errors += misnamed(folder, repo)
            errors += readme_errors(folder, by_folder.get(folder, {}), repo)
    return errors


def misnamed(folder, repo=REPO):
    """Markdown files in a subject folder that concept_paths() would skip (e.g. `3_Topic.md`, `03.Topic.md`)."""
    return [f"{p.relative_to(repo).as_posix()}: concept notes are named NN_Topic.md (two digits, an underscore)"
            for p in sorted(folder.glob("*.md")) if p.name != "README.md" and not TOPIC_RE.match(p.name)]

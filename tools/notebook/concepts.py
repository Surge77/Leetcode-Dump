"""Concept notes: the CS-fundamentals pages in Interview_Prep/<Subject>/.

A concept note is `Interview_Prep/<Subject>/NN_Topic.md` (or `System_Design/case_studies/<Name>.md`) laid out
like LeetcodeTemplates/ConceptTemplate.md: a title, one `**Subject:** ... · **Asked by:** ...` line, then the
sections in HEADINGS, in order. A note needs at least MIN_QUESTIONS `### Q:` headings and may not keep the
template's placeholders. Each subject's README.md lists every note. build_index.py runs concept_errors() in both
of its modes.

File names use an underscore after the number (`03_Normalization.md`), never a dot: `<digits>.` is how the
harness and the link fixer recognize LeetCode notes.
"""
import re
from pathlib import Path

from notebook.model import EMOJI_RE, REPO

PREP_DIR = "Interview_Prep"
SUBJECTS = ("DBMS", "SQL", "OOP", "OS", "Computer_Networks", "System_Design", "Java", "LLD", "GenAI",
            "Software_Engineering", "Web")
HEADINGS = ("One-Minute Answer", "Core Idea", "Details", "Interview Questions", "Gotchas", "Where I Used It",
            "Related", "Sources")
ASKED_BY = ("service", "product", "both")
MIN_QUESTIONS = 3
PLACEHOLDERS = ("Not written yet.", "Not answered yet.")

META_RE = re.compile(r"^\*\*Subject:\*\* (.+) · \*\*Asked by:\*\* (\w+)$", re.M)
QUESTION_RE = re.compile(r"^### Q: \S", re.M)
TOPIC_RE = re.compile(r"^\d\d_\w+\.md$")
# A row of the topic table (`| 07 | [Deadlocks](07_Deadlocks.md) | ...`) or a case study in a list.
ROW_RE = re.compile(r"^(?:\| \d\d \| |\* )\[.+?\]\(((?:\d\d_|case_studies/)[^)#\s]+\.md)\)", re.M)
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
    """(subject, asked by) from the metadata line, or None."""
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
        errors.append(f"{rel}: needs the line '**Subject:** <subject> · **Asked by:** <who>'")
    elif fields[1] not in ASKED_BY:
        errors.append(f"{rel}: 'Asked by' {fields[1]!r} is not one of {ASKED_BY}")
    body = sections(text)
    present = [h for h in body if h in HEADINGS]
    missing = [h for h in HEADINGS if h not in body]
    if missing:
        errors.append(f"{rel}: missing section(s) {', '.join(missing)}")
    elif present != list(HEADINGS):
        errors.append(f"{rel}: sections must come in the order {', '.join(HEADINGS)}")
    if EMOJI_RE.search(text):
        errors.append(f"{rel}: no emoji in notes")
    questions = len(QUESTION_RE.findall(body.get("Interview Questions", "")))
    if questions < MIN_QUESTIONS:
        errors.append(f"{rel}: needs at least {MIN_QUESTIONS} '### Q:' questions, has {questions}")
    if any(p in text for p in PLACEHOLDERS):
        errors.append(f"{rel}: still has placeholder text ({' / '.join(PLACEHOLDERS)})")
    return errors


def readme_errors(folder, notes, repo=REPO):
    """The subject README must list every one of `notes` (paths), and nothing that does not exist."""
    readme = folder / "README.md"
    rel = readme.relative_to(repo).as_posix()
    if not readme.exists():
        return [f"{rel}: missing"]
    listed = ROW_RE.findall(readme.read_text(encoding="utf-8").replace("\r\n", "\n"))
    links = [path.relative_to(folder).as_posix() for path in notes]
    errors = [f"{rel}: does not list {link}" for link in links if link not in listed]
    for link in listed:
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
        subject_dir = path.parent.parent if path.parent.name == "case_studies" else path.parent
        by_folder.setdefault(subject_dir, []).append(path)
    for subject in SUBJECTS:
        folder = repo / PREP_DIR / subject
        if folder.exists():
            errors += misnamed(folder, repo)
            errors += readme_errors(folder, by_folder.get(folder, []), repo)
    return errors


def misnamed(folder, repo=REPO):
    """Markdown files in a subject folder that concept_paths() would skip (e.g. `3_Topic.md`, `03.Topic.md`)."""
    return [f"{p.relative_to(repo).as_posix()}: concept notes are named NN_Topic.md (two digits, an underscore)"
            for p in sorted(folder.glob("*.md")) if p.name != "README.md" and not TOPIC_RE.match(p.name)]

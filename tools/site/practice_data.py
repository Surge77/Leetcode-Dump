"""Data for the site's Practice page (practice_page.py): the "Which pattern?" trainer and the "Which algorithm?"
flowchart.

Trainer: one item per LeetCode note with a Problem Statement and a Recognition Signal. The statement is shown
without the title or folder; the answer is the note's folder (its pattern). Wrong options come from CONFUSABLE,
the patterns most often mistaken for this one, never from a pattern the note's own tags say it uses (a sliding
window note tagged hashing would make "Arrays & Hashing" a fair answer); those are listed as "also fits".
Signal words are the KEYWORDS of the right pattern that occur in the statement, highlighted after an answer.

Flowchart: tools/site/flowchart.json is a tree of questions; each answer leads to another question or to a pattern
folder. Every folder named there gets EXAMPLES example notes: the ones on the most sheets, easier first.
"""
import html
import json
import re
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
FLOWCHART = Path(__file__).resolve().parent / "flowchart.json"

CONFUSABLE = {
    "Arrays_and_Hashing": ["Two_Pointers", "Sliding_Window", "Prefix_Sum", "Greedy"],
    "Two_Pointers": ["Sliding_Window", "Binary_Search", "Arrays_and_Hashing", "Greedy"],
    "Sliding_Window": ["Two_Pointers", "Prefix_Sum", "Arrays_and_Hashing", "DP"],
    "Binary_Search": ["Two_Pointers", "Greedy", "Top_K_Elements", "DP"],
    "Prefix_Sum": ["Sliding_Window", "Arrays_and_Hashing", "Range_Queries", "DP"],
    "Stack": ["Two_Pointers", "Top_K_Elements", "Strings", "Greedy"],
    "Linked_List": ["Two_Pointers", "Design", "Stack", "Divide_and_Conquer"],
    "Trees": ["Graphs", "Divide_and_Conquer", "Backtracking", "DP_Advanced"],
    "Trie": ["Strings", "Backtracking", "Trees", "Arrays_and_Hashing"],
    "Top_K_Elements": ["Arrays_and_Hashing", "Binary_Search", "Greedy", "Intervals"],
    "Intervals": ["Greedy", "Top_K_Elements", "Prefix_Sum", "Arrays_and_Hashing"],
    "Greedy": ["DP", "Intervals", "Top_K_Elements", "Binary_Search"],
    "Backtracking": ["DP", "Graphs", "Bit_Manipulation", "Divide_and_Conquer"],
    "Graphs": ["Graph_Shortest_Path", "Graph_Advanced", "Trees", "Backtracking"],
    "Graph_Shortest_Path": ["Graphs", "Graph_Advanced", "DP", "Top_K_Elements"],
    "Graph_Advanced": ["Graphs", "Graph_Shortest_Path", "Greedy", "Trees"],
    "DP": ["Greedy", "Backtracking", "DP_Knapsack", "DP_Grid_and_Strings"],
    "DP_Knapsack": ["DP", "Greedy", "Backtracking", "DP_Advanced"],
    "DP_Grid_and_Strings": ["DP", "Strings", "Graphs", "Backtracking"],
    "DP_Advanced": ["DP", "Backtracking", "Divide_and_Conquer", "Bit_Manipulation"],
    "Bit_Manipulation": ["Math", "Arrays_and_Hashing", "Backtracking", "DP_Advanced"],
    "Math": ["Bit_Manipulation", "Greedy", "Arrays_and_Hashing", "DP"],
    "Range_Queries": ["Prefix_Sum", "Divide_and_Conquer", "Top_K_Elements", "Binary_Search"],
    "Strings": ["Sliding_Window", "Two_Pointers", "Stack", "DP_Grid_and_Strings"],
    "Design": ["Linked_List", "Arrays_and_Hashing", "Top_K_Elements", "Stack"],
    "Divide_and_Conquer": ["Binary_Search", "Trees", "Range_Queries", "Backtracking"],
    "Matrix_and_Simulation": ["Arrays_and_Hashing", "Graphs", "Math", "Two_Pointers"],
}

KEYWORDS = {
    "Arrays_and_Hashing": ["duplicate", "frequency", "anagram", "appears", "distinct", "count"],
    "Two_Pointers": ["sorted", "pair", "palindrome", "in-place", "in place", "triplet"],
    "Sliding_Window": ["contiguous", "subarray", "substring", "window", "at most", "consecutive", "longest"],
    "Binary_Search": ["sorted", "minimum", "at least", "rotated", "capacity", "smallest", "log"],
    "Prefix_Sum": ["subarray", "sum", "range", "divisible", "equals k"],
    "Stack": ["parenthes", "bracket", "next greater", "nested", "evaluate", "valid", "histogram", "warmer"],
    "Linked_List": ["linked list", "node", "next", "cycle", "reverse", "merge"],
    "Trees": ["tree", "root", "depth", "ancestor", "subtree", "level", "leaf", "bst"],
    "Trie": ["prefix", "words", "dictionary", "starts with"],
    "Top_K_Elements": ["k-th", "kth", "k largest", "k smallest", "top k", "most frequent", "closest", "median"],
    "Intervals": ["interval", "overlap", "meeting", "start", "end"],
    "Greedy": ["minimum number", "maximum number", "jump", "schedule", "assign", "as many"],
    "Backtracking": ["all possible", "every possible", "all combinations", "permutation", "subsets", "combination",
                     "generate", "partition"],
    "Graphs": ["grid", "island", "connected", "graph", "edge", "neighbor", "prerequisite", "course", "order"],
    "Graph_Shortest_Path": ["shortest", "weight", "cheapest", "minimum time", "minimum cost", "path", "delay"],
    "Graph_Advanced": ["connected component", "redundant", "spanning", "connect all", "critical", "union"],
    "DP": ["number of ways", "minimum cost", "maximum", "distinct ways", "climb", "rob", "increasing"],
    "DP_Knapsack": ["subset", "partition", "target", "coins", "capacity", "sum"],
    "DP_Grid_and_Strings": ["edit", "subsequence", "common", "grid", "paths", "stock", "two strings"],
    "DP_Advanced": ["burst", "mask", "digit", "interval", "every node", "all nodes"],
    "Bit_Manipulation": ["bit", "xor", "binary representation", "power of two", "single"],
    "Math": ["modulo", "10^9 + 7", "prime", "gcd", "digit", "divisible", "factorial", "game"],
    "Range_Queries": ["update", "range sum", "queries", "query"],
    "Strings": ["pattern", "occurrence", "palindrome", "substring", "match"],
    "Design": ["implement", "class", "design", "operations"],
    "Divide_and_Conquer": ["merge sort", "halves", "inversion", "divide"],
    "Matrix_and_Simulation": ["matrix", "spiral", "rotate", "simulate", "board"],
}
EXAMPLES = 3
SECTION_RE = r"^## {}\s*\n(.*?)(?=^## |\Z)"


def section(text, name):
    match = re.search(SECTION_RE.format(re.escape(name)), text, re.S | re.M)
    return match.group(1).strip() if match else ""


def inline(text):
    """Escaped HTML for one line of Markdown: `code`, **bold**, *italic*, [links](...) as plain text."""
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![*\w])\*([^*\s][^*]*)\*(?!\*)", r"<em>\1</em>", out)
    return re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", out)


def to_html(markdown):
    """The small part of Markdown that statements and signals use: paragraphs, bullet lists, alerts."""
    blocks, items, para = [], [], []

    def flush():
        if para:
            blocks.append("<p>" + " ".join(para) + "</p>")
            para.clear()
        if items:
            blocks.append("<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>")
            items.clear()

    for raw in markdown.split("\n"):
        line = re.sub(r"^>\s?", "", raw).strip()
        if not line or re.fullmatch(r"\[!\w+\]", line):
            flush()
        elif re.match(r"[*-] ", line):
            if para:
                flush()
            items.append(inline(line[2:]))
        else:
            if items:
                flush()
            para.append(inline(line))
    flush()
    return "".join(blocks)


def plain(markdown):
    return re.sub(r"[`*>]", "", markdown).lower()


def signal_words(statement, folder):
    text = plain(statement)
    return [w for w in KEYWORDS.get(folder, []) if re.search(r"(?<![a-z])" + re.escape(w), text)]


def fitting(tags, folders):
    """Folders whose tags the note uses: fair answers too, so never offered as wrong ones."""
    return [f for f, info in folders.items() if set(tags) & set(info.get("tags_any", []))]


def trainer(notes, folders, link):
    """[item] for the trainer; `link(note)` is the note's page URL relative to the site root."""
    out = []
    for note in notes:
        text = note.path.read_text(encoding="utf-8")
        statement, signal = section(text, "Problem Statement"), section(text, "Recognition Signal")
        if not statement or not signal or note.folder not in folders:
            continue
        also = [f for f in fitting(note.tags, folders) if f != note.folder]
        wrong = [f for f in CONFUSABLE[note.folder] if f not in also]
        out.append({"n": note.number, "t": note.title, "d": note.difficulty, "u": link(note), "p": note.folder,
                    "s": to_html(statement), "g": to_html(signal), "x": wrong, "a": also,
                    "k": signal_words(statement, note.folder)})
    return out


def sheet_counts(sheets):
    """{problem number: how many sheets list it} from tools/sheets.json."""
    counts: dict[int, int] = {}
    for sheet in sheets.values():
        for topic in sheet.get("topics", []):
            for n in topic.get("problems", []):
                counts[n] = counts.get(n, 0) + 1
    return counts


def examples(notes, folder, counts, link):
    rank = {"Easy": 0, "Medium": 1, "Hard": 2}
    mine = sorted((n for n in notes if n.folder == folder),
                  key=lambda n: (-counts.get(n.number, 0), rank.get(n.difficulty, 3), n.number))
    return [{"n": n.number, "t": n.title, "d": n.difficulty, "u": link(n)} for n in mine[:EXAMPLES]]


def flowchart(notes, folders, link, sheets):
    """The flowchart from flowchart.json, with every pattern it names: title, cue and example notes."""
    tree = json.loads(FLOWCHART.read_text(encoding="utf-8"))
    counts = sheet_counts(sheets)
    named = sorted({f for node in tree["nodes"].values() for a in node["answers"] for f in a.get("patterns", [])})
    tree["patterns"] = {f: {"title": folders[f]["title"], "cue": folders[f].get("summary", ""),
                            "u": f"{f}/", "examples": examples(notes, f, counts, link)} for f in named}
    return tree


def patterns(folders):
    return {f: {"title": info["title"], "u": f"{f}/"} for f, info in folders.items()}

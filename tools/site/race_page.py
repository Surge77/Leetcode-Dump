"""Put "Brute force vs optimized" at the end of every note's Approach Ladder section (tools/site/build_site.py).

From what race_run.py measured: two bars with the steps each solution takes on the note's own input (a step is
a line of the solution run, as in the pointer animation), then, when the grown inputs gave enough sizes, a
log-log chart of the time each takes as n doubles, how much each one's time multiplies per doubling, the
complexities the Approach Ladder table states, and a table of every number. It is static HTML and SVG: no
script, and it reads the same without one.
"""
import ast
import html
import math
import re

from page_transforms import section_spans
from race_run import per_doubling

# Built-ins that loop over their argument in C: one step in the count, however long the argument. max() and
# min() loop only when given one iterable (max(best, x) does not); a generator argument runs as counted steps, but
# sorted() still sorts what it yields in C.
LOOPING_CALLS = {"max", "min", "sum", "sorted", "any", "all", "list", "set", "tuple", "dict", "Counter", "join",
                 "count", "index"}
W, H = 560, 230
LEFT, RIGHT, TOP, BOTTOM = 58, 118, 14, 34
GROWTH_NAMES = ((0.8, 1.25, "like n"), (1.7, 2.3, "like n²"), (2.6, 3.4, "like n³"))
SAME_SLOPE = 0.3  # exponents this close count as growing at the same rate
SLOWER = 1.1  # the optimized solution counts as slower past this ratio, not within timing noise


def hidden_loops(code):
    """Sorted names of the looping built-ins `code` calls, and `slice` when it copies a slice."""
    found = set()
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func, ast.Name) else (
                node.func.attr if isinstance(node.func, ast.Attribute) else "")
            generator = bool(node.args) and isinstance(node.args[0], ast.GeneratorExp) and name != "sorted"
            if (name in LOOPING_CALLS and len(node.args) >= 1 and not generator
                    and not (name in ("max", "min") and len(node.args) > 1)):
                found.add(name)
            elif name == "sort" and isinstance(node.func, ast.Attribute):
                found.add(name)
        elif isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Slice):
            found.add("slice")
    return sorted(found)


def stated(text, column=2):
    """(brute, optimal) from the Approach Ladder table's time column (3: space), or None without such rows."""
    rows = {}
    for line in text.split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) > column and cells[0] in ("Brute force", "Optimal"):
            rows.setdefault(cells[0], cells[column].replace("`", ""))
    return (rows["Brute force"], rows["Optimal"]) if len(rows) == 2 else None


def seconds(value):
    for unit, scale in (("s", 1), ("ms", 1e-3), ("µs", 1e-6)):
        if value >= scale:
            return f"{value / scale:.3g} {unit}"
    return f"{value * 1e9:.3g} ns"


def growth_text(factor):
    exponent = math.log2(factor) if factor and factor > 0 else 0
    name = next((n for lo, hi, n in GROWTH_NAMES if lo <= exponent <= hi), "")
    return f"×{factor:.1f}" + (f" ({name})" if name else "")


def listing(names):
    """`max() and slices like a[i:j]` for ["max", "slice"]."""
    words = [n + "()" if n != "slice" else "slices like a[i:j]" for n in names]
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def same_bars(same):
    top = max(same["brute"], same["optimized"])
    where = "the Dry Run input" if same["source"] == "dry run" else "LeetCode's first example"
    out = [f'<p>On <code>{html.escape(same["input"])}</code> ({where}):</p>']
    for label, kind, count in (("Brute force", "brute", same["brute"]), ("Optimized", "opt", same["optimized"])):
        out.append(f'<div class="nb-race__bar nb-race__bar--{kind}" style="--nb-w: {100 * count / top:.1f}%">'
                   f'<span>{label}</span><b>{count:,} steps</b></div>')
    b, o = same["brute"], same["optimized"]
    if b > o:
        out.append(f'<p class="nb-race__note">The optimized solution takes {b / o:.1f}× fewer steps.</p>')
    else:
        out.append('<p class="nb-race__note">On an input this small, brute force takes no more steps; '
                   'the difference shows as n grows.</p>')
    return out


def slower_why(points, text, brute_names):
    """A sentence for a chart where the optimized solution is still the slower one at the largest size both ran;
    "" when it is not."""
    both = [p for p in points if p[3] and p[4]]
    if not both or both[-1][4] <= SLOWER * both[-1][3]:
        return ""
    n, time, space = both[-1][0], stated(text), stated(text, 3)
    start = f"At n = {n} the brute force is still the faster one here: "
    if time and space and time[0] == time[1]:
        return start + f"both take {time[0]} time, and what the optimized solution saves is memory " \
                       f"({space[1]} instead of {space[0]})."
    built_in = [name for name in brute_names if name != "slice"] or brute_names
    if built_in:
        runs = "runs" if len(built_in) == 1 and built_in[0] != "slice" else "run"
        return start + f"its {listing(built_in)} {runs} in C, while the optimized solution loops in Python, so a " \
                       "better complexity does not show as a faster time at this size."
    return start + "the complexities describe the worst case as n grows, and these inputs need not reach it."


def chart(points):
    """The log-log SVG: x is n (each tick a doubling), y the time per call."""
    ns = [p[0] for p in points]
    times = [t for p in points for t in (p[3], p[4]) if t]
    x0, x1 = math.log2(min(ns)), math.log2(max(ns))
    y0, y1 = math.floor(math.log10(min(times))), math.ceil(math.log10(max(times)))
    y1 = max(y1, y0 + 1)

    def x(n):
        return LEFT + (math.log2(n) - x0) / max(x1 - x0, 1e-9) * (W - LEFT - RIGHT)

    def y(t):
        return H - BOTTOM - (math.log10(t) - y0) / (y1 - y0) * (H - TOP - BOTTOM)

    out = [f'<svg class="nb-race__svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="nb-race-cap">']
    for d in range(y0, y1 + 1):
        at = y(10 ** d)
        out.append(f'<line class="nb-race__grid" x1="{LEFT}" x2="{W - RIGHT}" y1="{at:.1f}" y2="{at:.1f}"/>'
                   f'<text class="nb-race__tick" x="{LEFT - 6}" y="{at + 3:.1f}" text-anchor="end">'
                   f'{seconds(10 ** d)}</text>')
    for n in ns:
        out.append(f'<text class="nb-race__tick" x="{x(n):.1f}" y="{H - BOTTOM + 14}" text-anchor="middle">{n}</text>')
    out.append(f'<text class="nb-race__axis" x="{(LEFT + W - RIGHT) / 2:.0f}" y="{H - 4}" text-anchor="middle">'
               'n (input size, doubling)</text>')
    for k, kind, label in ((3, "brute", "Brute force"), (4, "opt", "Optimized")):
        run = [(p[0], p[k]) for p in points if p[k]]
        if not run:
            continue
        path = " ".join(f"{x(n):.1f},{y(t):.1f}" for n, t in run)
        out.append(f'<polyline class="nb-race__line nb-race__line--{kind}" points="{path}"/>')
        out += [f'<circle class="nb-race__dot nb-race__dot--{kind}" cx="{x(n):.1f}" cy="{y(t):.1f}" r="3">'
                f'<title>{label}, n = {n}: {seconds(t)}</title></circle>' for n, t in run]
        n, t = run[-1]
        end = label if n == ns[-1] else f"{label} (too slow past n = {n})" if k == 3 else label
        out.append(f'<text class="nb-race__end nb-race__end--{kind}" x="{x(n) + 6:.1f}" y="{y(t) + 4:.1f}">'
                   f'{html.escape(end)}</text>')
    out.append("</svg>")
    return out


def numbers(points):
    rows = ["<tr><th>n</th><th>Brute force steps</th><th>time</th><th>Optimized steps</th><th>time</th></tr>"]
    for n, bs, os_, bt, ot in points:
        cells = [str(n), f"{bs:,}" if bs is not None else "stopped", seconds(bt) if bt else "",
                 f"{os_:,}" if os_ is not None else "stopped", seconds(ot) if ot else ""]
        rows.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
    return ["<details><summary>Every size measured</summary><table>", *rows, "</table></details>"]


def widget(race, text="", codes=("", "")):
    """The box's HTML, on lines with no blank line between them, so Markdown passes it through as one block."""
    out = ['<div class="nb-race" data-search-exclude>', '<p class="nb-race__title">Brute force vs optimized</p>']
    out += same_bars(race["same"])
    hidden = [(label, hidden_loops(code)) for label, code in zip(("Brute force", "The optimized solution"), codes)
              if code]
    notes = [f"{label} uses {listing(names)}" for label, names in hidden if names]
    if notes:
        out.append(f'<p class="nb-race__note">{html.escape("; ".join(notes))}: each call is one step here, however '
                   'much it loops inside. The timings below include that work.</p>')
    points = race.get("points")
    if points:
        b, o = per_doubling(points, 3), per_doubling(points, 4)
        said = stated(text)
        caption = (f"Time per call when n doubles: brute force {growth_text(b)}, optimized {growth_text(o)}."
                   if b and o else "Time per call as n doubles.")
        if said:
            caption += f" The Approach Ladder states {said[0]} and {said[1]} (worst case)."
            if b and o and abs(math.log2(b) - math.log2(o)) <= SAME_SLOPE and said[0] != said[1]:
                caption += (" Both grow at about the same rate here: these inputs do not reach the brute force's"
                            " worst case.")
        why = slower_why(points, text, hidden_loops(codes[0]) if codes[0] else [])
        caption += f" {why}" if why else ""
        caption += (" Inputs are random, shaped like the example" if race.get("mode") == "shaped"
                    else " Inputs repeat the example") + ", timed on the machine that built this site."
        out += ['<figure class="nb-race__chart">', *chart(points),
                f'<figcaption id="nb-race-cap">{html.escape(caption)}</figcaption>', "</figure>", *numbers(points)]
    out.append("</div>")
    return "\n".join(out)


def inject(text, race, codes=("", "")):
    """The page with the box at the end of its Approach Ladder section; unchanged without data or section."""
    if not race:
        return text
    lines = text.split("\n")
    for heading, start, end in section_spans(lines):
        if heading == "Approach Ladder":
            while end > start and not lines[end - 1].strip():
                end -= 1
            section = "\n".join(lines[start:end])
            return "\n".join(lines[:end] + ["", widget(race, section, codes), ""] + lines[end:])
    return text


def solution_codes(text):
    """(brute force code, optimized code) from a note's Markdown: its first and last python blocks."""
    blocks = re.findall(r"^```python[ \t]*\n(.*?)^```", text, re.S | re.M)
    return (blocks[0], blocks[-1]) if len(blocks) >= 2 else ("", "")

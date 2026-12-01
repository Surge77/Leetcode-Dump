"""`review.py blanks N`: fill in the key lines of a verified solution.

The optimized solution is copied with its most important expressions cut out and replaced by `__1__`, `__2__`,
...: branch and loop conditions, loop ranges, state updates inside loops, and returned expressions, preferring lines the
author commented (the comment stays as a hint). Writing the missing pieces shows whether you understand why each
line is written that way; reading the solution does not. The blanks are plain names, so the file still parses
and the judge rejects it until every blank is filled.
"""
import ast
import io
import json
import random
import tokenize
from dataclasses import dataclass
from pathlib import Path

DEFAULT_BLANKS = 3
LOOPS = (ast.For, ast.While, ast.AsyncFor)


@dataclass(frozen=True)
class Blank:
    row: int  # 1-based line in the solution
    start: int  # character offsets within that line
    end: int
    kind: str  # "condition", "loop", "update" or "return"
    score: int


def _is_trivial(expr):
    """Constants, bare names and empty containers teach nothing when blanked."""
    if isinstance(expr, (ast.Constant, ast.Name)):
        return True
    return isinstance(expr, (ast.List, ast.Tuple, ast.Set)) and not expr.elts \
        or isinstance(expr, ast.Dict) and not expr.keys


def _char_offset(line, byte_offset):
    """ast reports UTF-8 byte offsets; slicing a str needs character offsets."""
    return len(line.encode("utf-8")[:byte_offset].decode("utf-8"))


def _commented_rows(code):
    return {tok.start[0] for tok in tokenize.generate_tokens(io.StringIO(code).readline)
            if tok.type == tokenize.COMMENT}


def _has_arithmetic(expr):
    return any(isinstance(n, (ast.BinOp, ast.UnaryOp)) for n in ast.walk(expr))


def _is_alternative(node, used):
    """An unused snake_case method or function: an alternative version the judge never calls.

    LeetCode's entry points are camelCase or one word; helpers the solution calls are referenced somewhere.
    """
    return (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and "_" in node.name.strip("_")
            and node.name not in used)


def candidates(code):
    """Every expression worth blanking, as Blank records (at most one per line is used later)."""
    lines = code.splitlines()
    commented = _commented_rows(code)
    tree = ast.parse(code)
    used = ({n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
            | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)})
    found = []

    def visit(node, in_loop):
        for child in ast.iter_child_nodes(node):
            if _is_alternative(child, used):
                continue
            expr, kind = None, ""
            if isinstance(child, (ast.If, ast.While)):
                expr, kind = child.test, "condition"
            elif isinstance(child, (ast.For, ast.AsyncFor)) and _has_arithmetic(child.iter):
                expr, kind = child.iter, "loop"  # range(target, x - 1, -1), not enumerate(nums)
            elif isinstance(child, (ast.Assign, ast.AugAssign, ast.AnnAssign)) and in_loop:
                expr, kind = child.value, "update"
            elif isinstance(child, ast.Return):
                expr, kind = child.value, "return"
            if expr is not None and not _is_trivial(expr) and expr.lineno == expr.end_lineno:
                line = lines[expr.lineno - 1]
                score = 2 * (expr.lineno in commented) + (kind in ("condition", "loop")) + in_loop
                found.append(Blank(expr.lineno, _char_offset(line, expr.col_offset),
                                   _char_offset(line, expr.end_col_offset), kind, score))
            visit(child, in_loop or isinstance(child, LOOPS))

    visit(tree, False)
    return found


def choose(options, k, rng):
    """The k best-scoring blanks on distinct lines (ties broken by rng), in line order."""
    options = list(options)
    rng.shuffle(options)
    options.sort(key=lambda b: -b.score)
    picked, rows = [], set()
    for blank in options:
        if blank.row not in rows:
            picked.append(blank)
            rows.add(blank.row)
        if len(picked) == k:
            break
    return sorted(picked, key=lambda b: b.row)


def make(code, rng, k=DEFAULT_BLANKS):
    """(code with blanks, [{"blank", "row", "answer"}]) for up to k blanks."""
    lines = code.splitlines(keepends=True)
    answers = []
    for i, blank in enumerate(choose(candidates(code), k, rng), 1):
        line = lines[blank.row - 1]
        answers.append({"blank": f"__{i}__", "row": blank.row, "answer": line[blank.start:blank.end]})
        lines[blank.row - 1] = line[:blank.start] + f"__{i}__" + line[blank.end:]
    return "".join(lines), answers


def fill(blanked, answers):
    """Put the answers back: the inverse of make()."""
    for a in answers:
        blanked = blanked.replace(a["blank"], a["answer"], 1)
    return blanked


def write_drill(practice_dir, number, title, blanked, answers):
    practice_dir = Path(practice_dir)
    practice_dir.mkdir(exist_ok=True)
    target = practice_dir / f"blanks_{number}.py"
    header = (f"# Blanks drill: LeetCode {number}. {title}\n"
              f"# {len(answers)} key expressions of this verified solution were replaced by __1__, __2__, ...\n"
              "# Fill each one in, saying WHY it has to be written that way; then run\n"
              f"#     python tools/review.py check {number} {practice_dir.name}/{target.name}\n"
              f"# Stuck?  python tools/review.py blanks {number} --reveal\n\n")
    target.write_text(header + blanked, encoding="utf-8", newline="\n")
    shift = header.count("\n")
    saved = [dict(a, row=a["row"] + shift) for a in answers]
    (practice_dir / f".blanks_{number}.json").write_text(json.dumps(saved), encoding="utf-8")
    return target


def reveal(practice_dir, number):
    path = Path(practice_dir) / f".blanks_{number}.json"
    if not path.exists():
        raise SystemExit(f"no blanks drill for #{number}: run `python tools/review.py blanks {number}` first")
    return "\n".join(f"{a['blank']} (line {a['row']}): {a['answer']}"
                     for a in json.loads(path.read_text(encoding="utf-8")))


def new_rng(seed=None):
    return random.Random(seed)

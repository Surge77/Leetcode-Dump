"""Java source for checking a note's ```java Solution against LeetCode examples.

`driver(block, entry)` returns a Main.java that holds the note's Solution class unchanged (plus java.util
imports) and a main() that calls the method on every example and prints each result as one JSON line.
Only the simple LeetCode types the Java notes use are supported (see JAVA_TYPES); anything else raises
Unsupported and the block is only compiled.
"""
import json
import re

JAVA_TYPES = {
    "integer": "int", "long": "long", "double": "double", "boolean": "boolean", "string": "String",
    "character": "char", "integer[]": "int[]", "long[]": "long[]", "string[]": "String[]",
    "character[]": "char[]", "integer[][]": "int[][]", "list<integer>": "List<Integer>",
    "list<string>": "List<String>", "list<list<integer>>": "List<List<Integer>>",
    "list<list<string>>": "List<List<String>>",
}
IMPORTS = "import java.util.*;\nimport java.util.function.*;\nimport java.util.stream.*;\n"

FORMATTER = r"""
    static String q(String s) {
        StringBuilder b = new StringBuilder("\"");
        for (char c : s.toCharArray()) {
            if (c == '"' || c == '\\') b.append('\\');
            b.append(c);
        }
        return b.append('"').toString();
    }

    static String j(Object o) {
        if (o == null) return "null";
        if (o instanceof String s) return q(s);
        if (o instanceof Character c) return q(String.valueOf(c));
        if (o instanceof int[] a) return j(Arrays.stream(a).boxed().toList());
        if (o instanceof long[] a) return j(Arrays.stream(a).boxed().toList());
        if (o instanceof double[] a) return j(Arrays.stream(a).boxed().toList());
        if (o instanceof char[] a) return j(new String(a).chars().mapToObj(c -> (char) c).toList());
        if (o instanceof Object[] a) return j(Arrays.asList(a));
        if (o instanceof Collection<?> c) {
            StringJoiner out = new StringJoiner(",", "[", "]");
            for (Object x : c) out.add(j(x));
            return out.toString();
        }
        return String.valueOf(o);
    }
"""


class Unsupported(ValueError):
    pass


def java_type(kind):
    if kind not in JAVA_TYPES:
        raise Unsupported(f"type {kind}")
    return JAVA_TYPES[kind]


def literal(value, kind):
    """Java expression for a JSON value of LeetCode type `kind`."""
    java_type(kind)
    if kind in ("integer", "double"):
        return repr(value)
    if kind == "long":
        return f"{value}L"
    if kind == "boolean":
        return "true" if value else "false"
    if kind == "string":
        return json.dumps(value)
    if kind == "character":
        return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"
    if kind.endswith("[]"):
        inner = kind[:-2]
        return f"new {java_type(kind)}{{{', '.join(literal(v, inner) for v in value)}}}"
    inner = kind[len("list<"):-1]
    return f"new ArrayList<>(List.of({', '.join(literal(v, inner) for v in value)}))"


def solution_blocks(text):
    """Every ```java block of a note that defines class Solution."""
    blocks = re.findall(r"^```java[ \t]*\n(.*?)^```", text.replace("\r\n", "\n"), re.S | re.M)
    return [b for b in blocks if re.search(r"\bclass Solution\b", b)]


def split_imports(block):
    lines = block.splitlines()
    imports = [ln for ln in lines if ln.startswith("import ")]
    body = "\n".join(ln for ln in lines if not ln.startswith("import "))
    return "\n".join(imports), re.sub(r"\bpublic\s+class\s+Solution\b", "class Solution", body)


def call(entry, inputs, index):
    """Statements that run one example and print its result (or !ERR) as one line."""
    params, method = entry["params"], entry["method"]
    names = [f"a{index}_{i}" for i in range(len(params))]
    decls = " ".join(f"{java_type(k)} {n} = {literal(v, k)};" for n, v, k in zip(names, inputs, params))
    invoke = f"new Solution().{method}({', '.join(names)})"
    show = f"{invoke}; System.out.println(j({names[0]}));" if entry["return"] == "void" else \
        f"System.out.println(j({invoke}));"
    return (f"        try {{ {decls} {show} }}\n"
            f"        catch (Throwable e) {{ System.out.println(\"!ERR \" + e); }}\n")


def driver(block, entry, examples):
    """Main.java source: the Solution block plus one printed line per example."""
    imports, body = split_imports(block)
    calls = "".join(call(entry, ex, i) for i, ex in enumerate(examples)) if entry else ""
    return (f"{IMPORTS}{imports}\n\n{body}\n\npublic class Main {{{FORMATTER}\n"
            f"    public static void main(String[] args) {{\n{calls}    }}\n}}\n")

"""Checks for the notes in Trees/ added with tools/new_note.py."""
import random

from harness import TreeNode, build_tree, case
from tests_b10 import timed_call

R = random.Random(1373)


def random_tree(rng, values, chain=0.0):
    """A random binary tree holding `values` (one node each, in creation order), built without recursion.

    Each new node hangs on a random free child slot; with probability `chain` it takes the newest slot
    instead, which grows long paths (chain=1 is a right-leaning path)."""
    root = TreeNode(values[0])
    slots = [(root, "left"), (root, "right")]
    for v in values[1:]:
        k = len(slots) - 1 if rng.random() < chain else rng.randrange(len(slots))
        slots[k], slots[-1] = slots[-1], slots[k]
        parent, side = slots.pop()
        node = TreeNode(v)
        setattr(parent, side, node)
        slots += [(node, "left"), (node, "right")]
    return root


def inorder_nodes(root):
    out, stack, node = [], [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node)
        node = node.right
    return out


def balanced_bst(lo, hi):
    """BST on the keys lo..hi-1, depth about log2(hi - lo)."""
    if lo >= hi:
        return None
    mid = (lo + hi) // 2
    return TreeNode(mid, balanced_bst(lo, mid), balanced_bst(mid + 1, hi))


def random_bst_like(rng):
    """Usually a valid BST with one or two keys overwritten; sometimes pure noise."""
    n = rng.randint(1, 12)
    if rng.random() < 0.25:
        return random_tree(rng, [rng.randint(-8, 8) for _ in range(n)])
    root = random_tree(rng, list(range(n)))
    nodes = inorder_nodes(root)
    for node, key in zip(nodes, sorted(rng.sample(range(-15, 25), n))):
        node.val = key
    for _ in range(rng.choice([0, 0, 1, 2])):
        rng.choice(nodes).val = rng.randint(-15, 25)
    return root


@case(1373)
def _(h):
    brute, opt = h.lc_pair(1373, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for sol in (b, o):
        assert sol.maxSumBST(build_tree([1, 4, 3, 2, 4, 2, 5, None, None, None, None, None, None, 4, 6])) == 20
        assert sol.maxSumBST(build_tree([4, 3, None, 1, 2])) == 2
        assert sol.maxSumBST(build_tree([-4, -2, -5])) == 0
        assert sol.maxSumBST(build_tree([5, 4, 6, None, None, 3, 7])) == 16
        assert sol.maxSumBST(build_tree([2, 2, 2])) == 2
        assert sol.maxSumBST(build_tree([5, -2])) == 3
    for _ in range(400):
        root = random_bst_like(R)
        assert b.maxSumBST(root) == o.maxSumBST(root)
    big = balanced_bst(-20_000, 20_000)  # 40,000 nodes, every subtree is a BST
    expected = b.maxSumBST(big)
    got = []
    timed_call(lambda: got.append(o.maxSumBST(big)), 2)
    assert got == [expected]
    chain = TreeNode(1)
    tail = chain
    for v in range(2, 2_501):  # increasing right path: the whole tree is one BST
        tail.right = TreeNode(v)
        tail = tail.right
    assert o.maxSumBST(chain) == 2_500 * 2_501 // 2


@case(2385)
def _(h):
    brute, opt = h.lc_pair(2385, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for sol in (b, o):
        assert sol.amountOfTime(build_tree([1, 5, 3, None, 4, 10, 6, 9, 2]), 3) == 4
        assert sol.amountOfTime(build_tree([1]), 1) == 0
        assert sol.amountOfTime(build_tree([1, 5, 3, None, 4, 10, 6, 9, 2]), 9) == 5
        assert sol.amountOfTime(build_tree([1, 2, None, 3, None, 4]), 2) == 2
    for _ in range(400):
        values = R.sample(range(1, 80), R.randint(1, 25))
        root = random_tree(R, values, chain=R.choice([0.0, 0.5]))
        start = R.choice(values)
        assert b.amountOfTime(root, start) == o.amountOfTime(root, start), (values, start)
    n = 100_000
    values = R.sample(range(1, n + 1), n)
    path = random_tree(R, values, chain=1.0)  # a 100,000-deep path, start in the middle
    got = []
    timed_call(lambda: got.append(o.amountOfTime(path, values[n // 2])), 3)
    assert got == [max(n // 2, n - 1 - n // 2)]
    bushy = random_tree(R, values, chain=0.9)
    timed_call(lambda: o.amountOfTime(bushy, values[-1]), 3)


def min_swaps_exhaustive(arr):
    """Fewest swaps (any two positions) that sort a short list of distinct values, by BFS over the arrangements."""
    target = tuple(sorted(arr))
    seen, frontier, steps = {tuple(arr)}, [tuple(arr)], 0
    while target not in seen:
        steps += 1
        nxt = []
        for cur in frontier:
            for i in range(len(cur)):
                for j in range(i + 1, len(cur)):
                    lst = list(cur)
                    lst[i], lst[j] = lst[j], lst[i]
                    t = tuple(lst)
                    if t not in seen:
                        seen.add(t)
                        nxt.append(t)
        frontier = nxt
    return steps


def tree_from_levels(levels):
    """Tree whose level i holds levels[i] left to right (node j of a level hangs under node j // 2 above)."""
    nodes = [[TreeNode(v) for v in level] for level in levels]
    for upper, lower in zip(nodes, nodes[1:]):
        for j, child in enumerate(lower):
            setattr(upper[j // 2], "left" if j % 2 == 0 else "right", child)
    return nodes[0][0]


@case(2471)
def _(h):
    brute, opt = h.lc_pair(2471, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    for sol in (b, o):
        assert sol.minimumOperations(build_tree([1, 4, 3, 7, 6, 8, 5, None, None, None, None, 9, None, 10])) == 3
        assert sol.minimumOperations(build_tree([1, 3, 2, 7, 6, 5, 4])) == 3
        assert sol.minimumOperations(build_tree([1, 2, 3, 4, 5, 6])) == 0
        assert sol.minimumOperations(build_tree([10, 20, 30, 2, 3, 1, 4])) == 2
    for _ in range(300):  # small multi-level trees against the exhaustive per-level search
        sizes = [1]
        for _ in range(R.randint(1, 3)):
            sizes.append(R.randint(1, min(6, 2 * sizes[-1])))
        values = R.sample(range(1, 200), sum(sizes))
        levels, at = [], 0
        for size in sizes:
            levels.append(values[at:at + size])
            at += size
        expected = sum(min_swaps_exhaustive(level) for level in levels)
        root = tree_from_levels(levels)
        assert b.minimumOperations(root) == o.minimumOperations(root) == expected, levels
    for _ in range(400):
        values = R.sample(range(1, 100), R.randint(1, 30))
        root = random_tree(R, values, chain=R.choice([0.0, 0.3]))
        assert b.minimumOperations(root) == o.minimumOperations(root), values
    n = 100_000
    values = R.sample(range(1, n + 1), n)
    root = random_tree(R, values)
    timed_call(lambda: o.minimumOperations(root), 3)
    wide = random_tree(R, values[::-1], chain=0.0)
    timed_call(lambda: o.minimumOperations(wide), 3)


def perfect_tree(node_cls, depth, rng):
    """(root, levels) of a perfect tree of `depth` levels built from node_cls."""
    if depth == 0:
        return None, []
    levels = [[node_cls(rng.randint(-1000, 1000))]]
    for _ in range(depth - 1):
        nxt = []
        for parent in levels[-1]:
            parent.left, parent.right = node_cls(rng.randint(-1000, 1000)), node_cls(rng.randint(-1000, 1000))
            nxt += [parent.left, parent.right]
        levels.append(nxt)
    return levels[0][0], levels


def assert_linked(levels):
    for level in levels:
        for a, b in zip(level, level[1:] + [None]):
            assert a.next is b, (a.val, b and b.val)


@case(116)
def _(h):
    brute, opt = h.lc_pair(116, "Solution")
    for ns in (brute, opt):
        sol, node_cls = ns["Solution"](), ns["Node"]
        assert sol.connect(None) is None
        for depth in range(1, 11):
            for _ in range(3):
                root, levels = perfect_tree(node_cls, depth, R)
                assert sol.connect(root) is root
                assert_linked(levels)
    root, levels = perfect_tree(opt["Node"], 12, R)  # 4,095 nodes
    timed_call(lambda: opt["Solution"]().connect(root), 1)
    assert_linked(levels)

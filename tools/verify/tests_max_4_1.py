"""Max-constraint timing runs, part 4.1: one input at the upper constraints per note.

The optimized solution must finish inside the limit; VERIFY_TIMING=1 and `review.py check` enforce it.
"""
import random

from harness import ListNode, TreeNode, build_list, case, lc
from tests_b10 import timed_call

R = random.Random(401)


@case("5-max")
def _(h):
    s = "a" * 1000
    S = lc(5)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.longestPalindrome(s)), 2)
    assert out[0] == s


@case("9-max")
def _(h):
    x = 2147447412  # largest 32-bit palindrome
    S = lc(9)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isPalindrome(x)), 2)
    assert out[0] is True and S.isPalindrome(2**31 - 1) is False


@case("14-max")
def _(h):
    strs = ["a" * 200 for _ in range(200)]
    S = lc(14)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.longestCommonPrefix(strs)), 2)
    assert out[0] == "a" * 200


@case("21-max")
def _(h):
    a = sorted(R.randint(-100, 100) for _ in range(50))
    b = sorted(R.randint(-100, 100) for _ in range(50))
    l1, l2 = build_list(a), build_list(b)
    S = lc(21)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.mergeTwoLists(l1, l2)), 2)
    vals, node = [], out[0]
    while node:
        vals.append(node.val)
        node = node.next
    assert vals == sorted(a + b)


@case("27-max")
def _(h):
    nums = [R.randint(0, 50) for _ in range(100)]
    val = 50
    S = lc(27)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.removeElement(nums, val)), 2)
    assert val not in nums[: out[0]]


@case("33-max")
def _(h):
    n = 5000
    base = R.sample(range(-10**4, 10**4 + 1), n)
    base.sort()
    k = n // 2 + 1
    nums = base[k:] + base[:k]
    target = nums[-1]
    S = lc(33)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.search(nums, target)), 2)
    assert out[0] == n - 1


@case("42-max")
def _(h):
    n = 2 * 10**4
    height = [10**5] + [0] * (n - 2) + [10**5]
    S = lc(42)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.trap(height)), 2)
    assert out[0] == (n - 2) * 10**5


@case("49-max")
def _(h):
    base = [chr(97 + i % 26) for i in range(100)]
    strs = []
    for _ in range(10**4):
        R.shuffle(base)
        strs.append("".join(base))
    S = lc(49)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.groupAnagrams(strs)), 2)
    assert len(out[0]) == 1 and len(out[0][0]) == 10**4


@case("54-max")
def _(h):
    m = n = 10
    matrix = [[i * n + j - 50 for j in range(n)] for i in range(m)]
    S = lc(54)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.spiralOrder(matrix)), 2)
    assert sorted(out[0]) == sorted(v for row in matrix for v in row)
    assert out[0][:10] == matrix[0]


@case("58-max")
def _(h):
    s = "a" * 5000 + " " * 5000
    S = lc(58)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.lengthOfLastWord(s)), 2)
    assert out[0] == 5000


@case("66-max")
def _(h):
    digits = [9] * 100
    S = lc(66)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.plusOne(digits)), 2)
    assert out[0] == [1] + [0] * 100


@case("73-max")
def _(h):
    n = 200
    matrix = [[R.randint(1, 10**9) for _ in range(n)] for _ in range(n)]
    matrix[100][57] = 0
    matrix[3][190] = 0
    S = lc(73)["Solution"]()
    timed_call(lambda: S.setZeroes(matrix), 2)
    for r in range(n):
        for c in range(n):
            assert (matrix[r][c] == 0) == (r in (100, 3) or c in (57, 190))


@case("77-max")
def _(h):
    from math import comb
    n, k = 20, 10
    S = lc(77)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.combine(n, k)), 2)
    assert len(out[0]) == comb(n, k)
    assert out[0][0] == list(range(1, k + 1)) and out[0][-1] == list(range(n - k + 1, n + 1))


@case("82-max")
def _(h):
    vals = sorted(R.randint(-100, 100) for _ in range(300))
    head = build_list(vals)
    S = lc(82)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.deleteDuplicates(head)), 2)
    got, node = [], out[0]
    while node:
        got.append(node.val)
        node = node.next
    assert got == [v for v in vals if vals.count(v) == 1]


@case("90-max")
def _(h):
    nums = R.sample(range(-10, 11), 10)
    S = lc(90)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.subsetsWithDup(nums)), 2)
    assert len(out[0]) == 2**10 and len({tuple(s) for s in out[0]}) == 2**10


@case("98-max")
def _(h):
    n = 10**4
    root = TreeNode(0)
    cur = root
    for v in range(1, n):  # right-skewed chain, valid BST
        cur.right = TreeNode(v)
        cur = cur.right
    S = lc(98)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.isValidBST(root)), 2)
    assert out[0] is True
    cur.val = -5  # deepest node violates the bound of every ancestor
    assert S.isValidBST(root) is False


@case("105-max")
def _(h):
    n = 3000
    pre = sorted(R.sample(range(-3000, 3001), n))  # preorder == inorder: right-skewed chain
    S = lc(105)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.buildTree(pre, pre[:])), 2)
    depth, node = 0, out[0]
    while node:
        assert node.val == pre[depth] and node.left is None
        depth, node = depth + 1, node.right
    assert depth == n


@case("124-max")
def _(h):
    n = 3 * 10**4
    root = TreeNode(1000)
    cur = root
    for _ in range(n - 1):  # left-skewed chain, all positive
        cur.left = TreeNode(1000)
        cur = cur.left
    S = lc(124)["Solution"]()
    out = []
    timed_call(lambda: out.append(S.maxPathSum(root)), 2)
    assert out[0] == 1000 * n


@case("133-max")
def _(h):
    ns = lc(133)
    Node = ns["Node"]
    nodes = [Node(i + 1) for i in range(100)]
    for a in nodes:
        a.neighbors = [b for b in nodes if b is not a]  # complete graph, 4950 edges
    S = ns["Solution"]()
    out = []
    timed_call(lambda: out.append(S.cloneGraph(nodes[0])), 2)
    c = out[0]
    seen = {c}
    stack = [c]
    while stack:
        x = stack.pop()
        assert len(x.neighbors) == 99
        for y in x.neighbors:
            if y not in seen:
                seen.add(y)
                stack.append(y)
    assert len(seen) == 100 and all(x not in nodes for x in seen)


@case("141-max")
def _(h):
    n = 10**4
    nodes = [ListNode(i) for i in range(n)]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    S = lc(141)["Solution"]()
    assert S.hasCycle(nodes[0]) is False
    nodes[-1].next = nodes[0]  # cycle through the whole list
    out = []
    timed_call(lambda: out.append(S.hasCycle(nodes[0])), 2)
    assert out[0] is True

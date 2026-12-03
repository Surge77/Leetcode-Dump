# Trie

A tree of characters for prefix queries over many words. Cue: autocomplete, "starts with", word search on a board, maximum XOR (binary trie).

## Recognise it

* Many words and prefix questions: autocomplete, "starts with", replace words by their shortest root.
* Word search for a whole dictionary on a board (one trie walk instead of one search per word).
* Maximum XOR of two numbers: a binary trie over the bits.

## Core idea

A tree whose edges are characters; each node marks whether a word ends there. Insert and lookup cost O(word length), independent of how many words are stored, and shared prefixes are stored once.

## Template

Every line that matters is numbered; the table under each block says what it does and why it is written that way.

### A. Insert and search by walking letters (Implement Trie, Design Add and Search Words)

```python
class Trie:
    def __init__(self):
        self.root = {}  # (1)

    def insert(self, word):
        node = self.root
        for ch in word:  # (2)
            node = node.setdefault(ch, {})  # (3)
        node["$"] = True  # (4)

    def _walk(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node:  # (5)
                return None
            node = node[ch]
        return node  # (6)

    def search(self, word):
        node = self._walk(word)
        return node is not None and "$" in node  # (7)

    def starts_with(self, prefix):
        return self._walk(prefix) is not None  # (8)


t = Trie()
t.insert("apple")
assert t.search("apple") and not t.search("app") and t.starts_with("app") and not t.starts_with("apt")
t.insert("app")
assert t.search("app") and t.starts_with("") and not t.search("")
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | The root is an empty dict | Every node is a dict from a letter to the child node. The root stands for the empty prefix and holds no letter itself. |
| 2 | One step per letter | The cost is the length of the word, however many words are stored. |
| 3 | Go to the child for `ch`, creating it if it is missing | `setdefault` returns the existing child or stores and returns a new `{}`. Words with a common prefix share nodes, and there is no `if ch not in node` plus a second lookup. |
| 4 | Mark that a word ends on this node | Without a marker `"app"` would count as a word just because `"apple"` passes through it. `"$"` cannot clash with a letter key. |
| 5 | A letter with no child: stop | No stored word starts with this prefix. Returning `None`, not the root, keeps "nothing found" apart from the empty prefix, which does exist. |
| 6 | Return the node where the prefix ends | `search` and `starts_with` need the same walk and differ only in the question they ask of the node, so the walk is written once. |
| 7 | A word only if its end marker is there | `node is not None` comes first, because `"$" in None` raises `TypeError`. The path to `"app"` can exist while the word does not. |
| 8 | A prefix exists if the walk got there | No marker needed: nodes are only ever created by `insert`, so a node that exists has a stored word through it. |

### Trace: insert `"apple"`, then query

| call | what the walk does | result |
|---|---|---|
| `insert("apple")` | creates root, a, p, p, l, e; puts `"$"` on the last node | |
| `search("app")` | reaches the second `p`; that node has no `"$"` | False |
| `starts_with("app")` | reaches the same node | True |
| `search("apple")` | reaches the `e` node, which has `"$"` | True |
| `starts_with("apt")` | the `p` node has no child `t`: `_walk` returns `None` | False |

### B. The trie guides another search: prune the board walk (Word Search II)

```python
def find_words(board, words):
    root = {}
    for w in words:  # (1)
        node = root
        for ch in w:
            node = node.setdefault(ch, {})
        node["$"] = w  # (2)
    m, n = len(board), len(board[0])
    found = []

    def dfs(r, c, parent):  # (3)
        ch = board[r][c]
        node = parent.get(ch)  # (4)
        if node is None:
            return
        if "$" in node:  # (5)
            found.append(node.pop("$"))
        board[r][c] = "#"  # (6)
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < m and 0 <= nc < n and board[nr][nc] in node:  # (7)
                dfs(nr, nc, node)
        board[r][c] = ch  # (8)
        if not node:  # (9)
            del parent[ch]

    for r in range(m):
        for c in range(n):
            dfs(r, c, root)
    return found


grid = [["o", "a", "a", "n"], ["e", "t", "a", "e"], ["i", "h", "k", "r"], ["i", "f", "l", "v"]]
assert sorted(find_words(grid, ["oath", "pea", "eat", "rain"])) == ["eat", "oath"]
assert grid[0] == ["o", "a", "a", "n"]  # every cell was restored
assert find_words([["o", "a", "t"]], ["oat", "oak"]) == ["oat"] and find_words([["a", "a"]], ["aaa"]) == []
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Put every word into one trie | One walk of the board then looks for all the words at once. Searching the board once per word walks the same paths again and again. |
| 2 | The end marker holds the word itself | The answer is read straight from the node, with no path to rebuild. It also says "not found yet": line 5 removes it. |
| 3 | `parent` is the trie node for the path so far | The trie node moves in step with the board cell, so each step costs one dict lookup. |
| 4 | The child for this cell's letter | `None` means no word continues with this letter, so the path stops here. This pruning is why a trie beats checking each word separately. |
| 5 | A word ends here: collect it and delete the marker | `pop` keeps another path to the same word from adding it a second time. |
| 6 | Mark this cell as used | A cell may be used once per word. `#` matches no child. |
| 7 | Step to a neighbour only if it is inside the board and its letter is a child | The test reads the **current** `node`, so branches pruned by an earlier neighbour are skipped without a call. |
| 8 | Restore the cell | Paths from other starting cells need this letter. This is the un-choose of backtracking. |
| 9 | Remove an empty node from its parent | When every word below has been found, nothing is left to reach through this branch. Later walks skip it, so a board with few words left stops being re-walked. |

### Trace: `board = [["o", "a", "t"]]`, `words = ["oat", "oak"]`

| call | letter | what happens |
|---|---|---|
| `dfs(0, 0, root)` | o | the root has `o`; no marker; mark the cell; the neighbour `a` is a child |
| `dfs(0, 1, o-node)` | a | the `o` node has `a`; no marker; the neighbour `t` is a child |
| `dfs(0, 2, a-node)` | t | the `a` node has `t`, and it carries the marker: collect **"oat"**; no neighbour fits; restore; the `t` node is empty, so line 9 deletes it |
| back in `dfs(0, 1, ...)` | a | restore; the `a` node still has the child `k` (for "oak"), so it stays |
| `dfs(0, 1, root)`, `dfs(0, 2, root)` | a, t | the root has no `a` or `t`: return at once |

### C. A binary trie: maximum XOR (Maximum XOR of Two Numbers in an Array)

```python
def max_xor(nums):
    bits = max(nums).bit_length()  # (1)
    trie = [[0, 0]]  # (2)
    for x in nums:
        node = 0
        for bit in range(bits - 1, -1, -1):  # (3)
            b = (x >> bit) & 1
            if not trie[node][b]:  # (4)
                trie.append([0, 0])
                trie[node][b] = len(trie) - 1
            node = trie[node][b]  # (5)
    best = 0
    for x in nums:
        node = cur = 0
        for bit in range(bits - 1, -1, -1):
            b = (x >> bit) & 1
            if trie[node][b ^ 1]:  # (6)
                cur |= 1 << bit  # (7)
                node = trie[node][b ^ 1]
            else:
                node = trie[node][b]  # (8)
        best = max(best, cur)
    return best  # (9)


assert max_xor([3, 10, 5, 25, 2, 8]) == 28 and max_xor([3, 5, 6]) == 6
assert max_xor([0]) == 0 and max_xor([5]) == 0 and max_xor([2 ** 31 - 1, 0]) == 2 ** 31 - 1
```

| # | What it does | Why it is written this way |
|---|---|---|
| 1 | Number of bits of the largest value | Every number is spelled with the same length, leading zeros included, so all paths are equally deep and bit `k` of one number lines up with bit `k` of another. For `[0]` the depth is 0 and the answer is 0. |
| 2 | The trie is a list of `[child on 0, child on 1]` | Node 0 is the root. The root is never a child, so the index 0 can mean "no child". That needs no dict and no separate flag. |
| 3 | Insert from the highest bit down | A higher bit outweighs every lower bit together, so the top bit must be at the top of the trie for the greedy walk below. |
| 4 | Create the child when it is missing | The new node is appended at the end, and its index is `len(trie) - 1`. |
| 5 | Step down | |
| 6 | Is there a stored number whose bit here is the **opposite** of `x`'s? | The bits of an XOR are 1 where the two numbers differ. A 1 here is worth more than anything the lower bits can add, so take it whenever it is possible. |
| 7 | Set this bit of the answer | `cur` becomes the largest `x ^ y` over the stored numbers `y`. |
| 8 | No opposite child: follow the same bit | That is the only way down, and it gives a 0 here. One of the two children always exists, because every path is `bits` long. |
| 9 | The best over all `x` | |

### Trace: `nums = [3, 5, 6]`, the query for `x = 3` (`011`)

| bit | bit of `x` | opposite child present? | `cur` after | walks into |
|---|---|---|---|---|
| 2 | 0 | yes: 5 (`101`) and 6 (`110`) start with 1 | `100` | prefix `1` |
| 1 | 1 | yes: 5 has a 0 here | `110` | prefix `10` |
| 0 | 1 | no: only `101` is stored | `110` | prefix `101` |

So 3 pairs best with 5, and `3 ^ 5 = 6`. The other queries give 6 (for 5) and 5 (for 6), so the answer is **6**.

### The slots each problem fills in

| Slot | Where | Examples |
|---|---|---|
| What a node stores | A: lines 1, 4; B: line 2; C: line 2 | a dict of children plus an end marker (Implement Trie, Design Add and Search Words); the whole word (Word Search II); two child slots in a list (Maximum XOR of Two Numbers, Maximum XOR With an Element From Array) |
| The alphabet | A: line 3; C: line 2 | letters as dict keys; bits as the two slots `0` and `1` |
| What drives the walk | A: line 2; B: line 3; C: lines 3, 6 | the letters of a word; a path through a board; the bits of a number, high to low |
| What the query asks of the node | A: lines 7-8 | the end marker (`search`) or just arriving (`starts_with`); a `.` wildcard in Design Add and Search Words tries every child, so the walk becomes a DFS |
| Pruning | B: lines 4, 9 | no child for this letter; a branch with nothing left to find |
| Offline order | C | Maximum XOR With an Element From Array sorts the queries by their limit `m` and inserts the numbers `<= m` just before each query |
| No trie needed | | Search Suggestions System: sort the words and use `bisect_left` to jump to the prefix; the three suggestions follow it |

## Pitfalls

* Mark word ends explicitly; "app" being a prefix of "apple" doesn't make it a word.
* Word Search II: prune found words from the trie, or the search revisits dead branches.
* Memory: dict-per-node is simple; an array of 26 children is faster but heavier.

<!-- generated:ladder -->

### Problems, easiest first (7: 0 easy, 4 medium, 3 hard)

Generated by `python tools/build_index.py`. Sheets: N150 = NeetCode 150, TI150 = Top Interview 150, A2Z = Striver A2Z, G169 = Grind 169, LC75 = LeetCode 75.

| # | Problem | Difficulty | Tags | Sheets | Status |
|---|---|---|---|---|---|
| 208 | [Implement Trie (Prefix Tree)](208.Implement_Trie_Prefix_Tree.md) | Medium | trie, design | N150 TI150 A2Z G169 LC75 | Review |
| 211 | [Design Add and Search Words Data Structure](211.Design_Add_and_Search_Words_Data_Structure.md) | Medium | trie, design | N150 TI150 G169 | Review |
| 421 | [Maximum XOR of Two Numbers in an Array](421.Maximum_XOR_of_Two_Numbers_in_an_Array.md) | Medium | trie, bit-manipulation | A2Z | Review |
| 1268 | [Search Suggestions System](1268.Search_Suggestions_System.md) | Medium | trie, binary-search, sorting | LC75 | Review |
| 212 | [Word Search II](212.Word_Search_II.md) | Hard | trie, backtracking, grid-graph | N150 TI150 G169 | Review |
| 336 | [Palindrome Pairs](336.Palindrome_Pairs.md) | Hard | palindromes, hashing, trie | G169 | Review |
| 1707 | [Maximum XOR With an Element From Array](1707.Maximum_XOR_With_an_Element_From_Array.md) | Hard | trie, bit-manipulation, sorting |  | Review |

### Same pattern, filed elsewhere (2)

| # | Problem | Difficulty | Folder | Status |
|---|---|---|---|---|
| 139 | [Word Break](../DP/139.Word_Break.md) | Medium | DP | Review |
| 588 | [Design In-Memory File System](../Design/588.Design_In-Memory_File_System.md) | Hard | Design | Review |

<!-- /generated:ladder -->

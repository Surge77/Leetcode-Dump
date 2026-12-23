# Bloom Filters

**Subject:** System Design · **Status:** Draft · **Asked by:** product

## One-Minute Answer

A **Bloom filter** is a small bit array that answers "have I seen this key?" with either **"definitely not"** or
**"probably yes"**. To add a key, hash it `k` times and set those `k` bits. To look it up, check the same `k` bits: if
one of them is 0, the key was never added. If all are 1, it was probably added, but other keys may have set those bits
(a **false positive**). It never says "no" about a key that was added. It stores no keys, so it is tiny: about 10 bits
per key give 1% false positives, however long the keys are. Put it in front of something slow, such as a disk read
or a database query, to skip the work for keys that do not exist. A plain filter cannot delete a key or list its keys.

## Core Idea

```text
add "cat":  hashes to 1, 4, 9      add "dog":  hashes to 4, 6, 12

index   0  1  2  3  4  5  6  7  8  9 10 11 12 13
bit     0  1  0  0  1  0  1  0  0  1  0  0  1  0

look up "cow":  2, 6, 9   -> bit 2 is 0             -> definitely not there
look up "cat":  1, 4, 9   -> all 1                  -> probably there (true)
look up "emu":  1, 6, 12  -> all 1, set by the others -> probably there (false positive)
```

Adding only turns bits from 0 to 1. That is why a key that was added always finds its bits set, and also why a key
cannot be removed: clearing bit 4 for "cat" would make "dog" disappear as well.

## Details

### Measured: the error rate and the formula

```python
import hashlib
import math


class BloomFilter:
    def __init__(self, n, bits_per_key):
        self.size = n * bits_per_key
        self.k = max(1, round(bits_per_key * math.log(2)))  # the best number of hashes
        self.bits = bytearray(self.size)                    # one byte per bit here, to keep the code short

    def _places(self, key):
        digest = hashlib.md5(key.encode()).digest()
        a = int.from_bytes(digest[:8], "big")
        b = int.from_bytes(digest[8:], "big") | 1
        return [(a + i * b) % self.size for i in range(self.k)]  # k places from two hashes

    def add(self, key):
        for place in self._places(key):
            self.bits[place] = 1

    def might_contain(self, key):
        return all(self.bits[place] for place in self._places(key))


def false_positives(n, bits_per_key):
    bloom = BloomFilter(n, bits_per_key)
    for i in range(n):
        bloom.add(f"user:{i}")
    assert all(bloom.might_contain(f"user:{i}") for i in range(n))  # never a wrong "no"
    return sum(bloom.might_contain(f"stranger:{i}") for i in range(n)) / n


n = 10_000
assert 0.08 < false_positives(n, 5) < 0.11     # 5 bits per key:  about 9%
assert 0.005 < false_positives(n, 10) < 0.012  # 10 bits per key: about 0.8%
assert false_positives(n, 15) < 0.003          # 15 bits per key: about 0.07%

bits_of_keys = sum(len(f"user:{i}") for i in range(n)) * 8  # the characters alone, without any overhead
assert bits_of_keys > 7 * (10 * n)                          # 7 times a filter with 10 real bits per key
```

### Choosing the size

With `m` bits, `n` keys and `k` hashes:

| What | Formula | Example for 1,000,000 keys at 1% |
|---|---|---|
| False positive rate | `(1 - e^(-kn/m))^k` | 0.01 |
| Bits needed for rate `p` | `m = -n · ln p / (ln 2)²` | 9.6 million bits, 1.2 MB |
| Best number of hashes | `k = (m/n) · ln 2` | 7 |

* Numbers to remember: **10 bits per key, 7 hashes, about 1%**. Every 4.8 bits more per key divide the rate by 10.
* With the best `k`, about half of the bits are set.
* The formulas hold for large filters. With only a few keys the rate is much higher, so use a minimum size (strata
  uses at least 64 bits).
* You must know roughly how many keys will come. A filter that is filled beyond its size keeps working, but it says
  "probably yes" more and more often.

### Details that come up

* **Two hashes are enough.** The `k` places can be computed as `h1 + i · h2`, which is as good as `k` independent
  hash functions and much cheaper.
* **Deleting:** a *counting* Bloom filter has a small counter instead of each bit (about 4 times the memory). A
  *cuckoo filter* stores short fingerprints and can delete too. Often it is easiest to build the filter again.
* **Growing:** you cannot resize it, because the keys are not stored. Build a new one from the original data, or add
  a second, larger filter and ask both.
* **Combining:** two filters of the same size and with the same hashes are merged with a bitwise OR.

## Interview Questions

### Q: Why are there false positives but no false negatives?

Adding a key sets all its bits, and no bit ever goes back to 0. So a key that was added always finds all its bits set,
and a single 0 proves that it was not added. The other way around there is no proof: all bits of a new key can have
been set by other keys, each by a different one.

*Follow-ups:* what does a false positive cost you (one unneeded disk read or query, and never a wrong result, as long
as the real store has the last word).

### Q: Where would you put one in a design?

In front of a slow lookup that often finds nothing. An LSM database asks the filter of each file before it reads the
file. A cache in front of a database uses it against requests for keys that do not exist (*cache penetration*). A
sign-up form can use it to say at once that a username is free, and asks the database only for "probably taken". A web
crawler uses it to skip pages it has seen, and accepts that it misses a few new ones.

This works only if every key in the store is also in the filter, so add a new key to the filter before or together
with the store. For usernames, the database still needs its unique constraint, since two people can sign up at once.

*Follow-ups:* when is it useless (if most lookups find their key, since the filter then says "probably yes" and the
read happens anyway).

### Q: How big is a filter for 100 million keys with 1% false positives?

About 9.6 bits per key, so 960 million bits or 120 MB, with 7 hashes. A hash set of the same keys would need several
gigabytes.

*Follow-ups:* and for 0.1% (4.8 bits more per key, about 180 MB).

## Gotchas

* "Probably yes" has to be checked in the real store. If you cannot check, you must be able to live with wrong answers.
* Python's `hash()` for strings changes with every process, so a filter saved to disk would be useless later. Use a
  stable hash.
* Too many hashes are as bad as too few: the array fills up faster and every lookup costs more.

## Where I Used It

strata, my [LSM-tree storage engine](https://github.com/Surge77/strata), writes one Bloom filter into every SSTable:
10 bits per key and 7 probes from a single 64-bit hash (double hashing). In its benchmark, a lookup of a missing key
became about 25 times faster (87 µs to 3.3 µs), because the filters stopped almost all of the 20 to 32 file reads per
miss. The files were already in the operating system's memory, so this is without waiting for a disk. About 0.8% of
the checks were false positives, as the formula says.

## Related

* [System Design index](README.md)
* Previous: [Distributed Transactions, Sagas and Event Sourcing](12_Distributed_Transactions_and_Events.md)
* [Caching](03_Caching.md) for cache penetration
* [DBMS: Indexing](../DBMS/07_Indexing.md) for LSM trees and B+ trees
* [706. Design HashMap](../../Design/706.Design_HashMap.md): exact answers, but it has to store every key

## Sources

Burton H. Bloom, "Space/Time Trade-offs in Hash Coding with Allowable Errors" (CACM 1970). Kirsch and Mitzenmacher,
"Less Hashing, Same Performance: Building a Better Bloom Filter" (ESA 2006) for the two-hash method. Broder and
Mitzenmacher, "Network Applications of Bloom Filters: A Survey" (2004) for the formulas. Fan et al., "Cuckoo Filter:
Practically Better Than Bloom" (CoNEXT 2014). strata's phase 06 journal for the measured numbers.

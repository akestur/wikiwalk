"""Pass 1: sum onward link-clicks per source page; keep pages with >= FLOOR.
Reads links.tsv (cols: referer<TAB>resource<TAB>n), writes keep.tsv (source<TAB>tot).
"""
import time
from collections import defaultdict

FLOOR = 1000  # minimum total onward clicks for a page to be covered

t = time.time()
tot = defaultdict(int)
with open("links.tsv", "rb") as f:
    for line in f:
        i = line.find(b"\t"); j = line.find(b"\t", i + 1)
        if j < 0:
            continue
        try:
            n = int(line[j + 1:].rstrip())
        except ValueError:
            continue
        tot[line[:i]] += n

kept = 0
with open("keep.tsv", "wb") as out:
    for s, v in tot.items():
        if v >= FLOOR:
            out.write(s + b"\t" + str(v).encode() + b"\n"); kept += 1
print("distinct sources: %d | kept (tot>=%d): %d | %.1fs"
      % (len(tot), FLOOR, kept, time.time() - t))

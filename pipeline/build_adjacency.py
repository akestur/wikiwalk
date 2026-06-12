"""Pass 2: for each KEEP source, capture its true total + top-K onward targets.
Reads keep.tsv + links.tsv, writes adj.pkl: {title: (tot, [(target, n), ... top K])}.
Memory-light: only KEEP sources are tracked; lists are trimmed during the scan.
"""
import time, pickle

TOPK = 10
TRIM_AT = 48  # trim a source's running list once it exceeds this

t = time.time()
tot, keepset = {}, set()
with open("keep.tsv", "rb") as f:
    for line in f:
        s, v = line.rstrip().split(b"\t")
        tot[s] = int(v); keepset.add(s)

acc = {}
with open("links.tsv", "rb") as f:
    for line in f:
        i = line.find(b"\t")
        s = line[:i]
        if s not in keepset:
            continue
        j = line.find(b"\t", i + 1)
        if j < 0:
            continue
        try:
            n = int(line[j + 1:].rstrip())
        except ValueError:
            continue
        tgt = line[i + 1:j].decode("utf-8", "replace")
        lst = acc.get(s)
        if lst is None:
            acc[s] = [(n, tgt)]
        else:
            lst.append((n, tgt))
            if len(lst) > TRIM_AT:
                lst.sort(reverse=True); del lst[TOPK:]

adj = {}
for s, lst in acc.items():
    lst.sort(reverse=True)
    adj[s.decode("utf-8", "replace")] = (tot[s], [(tg, nn) for nn, tg in lst[:TOPK]])
pickle.dump(adj, open("adj.pkl", "wb"), protocol=4)
print("adjacency for %d pages | %.1fs" % (len(adj), time.time() - t))

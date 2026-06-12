"""Pass 3: build popularity-ranked onward trails per page and shard them.
Reads adj.pkl, writes ../extension/shards/<id>.json and ../extension/meta.json.

Per page: take the top onward links (first hops) ranked by click-share, and
extend each greedily along its most-popular continuation while the cumulative
path-probability stays above EXT_THRESH (dynamic depth, max MAX_DEPTH hops).
The displayed weight is the first-hop click-share.

Sharding: pages are bucketed by FNV-1a-32(title) % NSHARDS. The extension's
content.js uses the identical hash to fetch only the relevant shard.
"""
import pickle, json, os, time, datetime

N_TRAILS = 5
MAX_DEPTH = 4
EXT_THRESH = 0.006     # extend while cumulative prob >= this
MIN_FIRSTHOP = 0.005   # ignore first hops below this share (noise)
NSHARDS = 256

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "extension")


def fnv1a(s):
    h = 0x811c9dc5
    for b in s.encode("utf-8"):
        h ^= b; h = (h * 0x01000193) & 0xFFFFFFFF
    return h


def main():
    t = time.time()
    adj = pickle.load(open("adj.pkl", "rb"))

    def best_onward(node, path):
        a = adj.get(node)
        if not a or a[0] <= 0:
            return None
        tot = a[0]
        for tg, n in a[1]:
            if tg in path:
                continue
            return tg, n / tot
        return None

    buckets = [{} for _ in range(NSHARDS)]
    npages = ntrails = 0
    for src, (tot, targets) in adj.items():
        if tot <= 0:
            continue
        trails = []
        for tg, n in targets[:8]:
            if tg == src:
                continue
            share = n / tot
            if share < MIN_FIRSTHOP:
                continue
            path = [src, tg]; cum = share
            while len(path) - 1 < MAX_DEPTH:
                nx = best_onward(path[-1], path)
                if not nx:
                    break
                t2, p = nx
                if cum * p < EXT_THRESH:
                    break
                path.append(t2); cum *= p
            trails.append({"trail": path, "weight": round(share, 4)})
            if len(trails) >= N_TRAILS:
                break
        if not trails:
            continue
        buckets[fnv1a(src) % NSHARDS][src] = trails
        npages += 1; ntrails += len(trails)

    os.makedirs(os.path.join(OUT, "shards"), exist_ok=True)
    sd = os.path.join(OUT, "shards")
    for f in os.listdir(sd):
        if f.endswith(".json"):
            os.remove(os.path.join(sd, f))
    for i, b in enumerate(buckets):
        json.dump(b, open(os.path.join(sd, f"{i}.json"), "w"),
                  ensure_ascii=False, separators=(",", ":"))
    json.dump({"_meta": {
        "source": "English Wikipedia Clickstream (dumps.wikimedia.org)",
        "generated": datetime.date.today().isoformat(),
        "pages": npages, "shards": NSHARDS, "hash": "fnv1a-32 % 256",
        "ranking": "popularity (first-hop click-share)",
        "depth": "dynamic; greedy continuation while cumulative prob>=%.3f, max %d hops" % (EXT_THRESH, MAX_DEPTH),
        "weight_meaning": "share of onward link-clicks taking the first hop",
        "floor": "pages with >=1000 total onward clicks"}},
        open(os.path.join(OUT, "meta.json"), "w"))
    print("pages: %d | trails: %d | %.1fs" % (npages, ntrails, time.time() - t))


if __name__ == "__main__":
    main()

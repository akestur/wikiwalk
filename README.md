# Wikiwalk

A Chrome extension (Manifest V3) that, on an English Wikipedia article, shows the
top onward **reading trails** other readers take from that page — a ranked list of
multi-hop routes with weights, not a branching graph.

Built end-to-end from the real **English Wikipedia Clickstream** dump. Covers
**~272,000 pages** (every article with ≥1000 onward clicks/month). All data is
**bundled inside the extension** as sharded static files — no database, no server,
no network calls beyond the extension's own files.

```
Popular trails from here
1. Mathematics → Science → Hypothesis → Explanation → Proposition   15.3%
2. Mathematics → Number theory → Integer                             9.3%
3. Mathematics → Theorem → Logic                                     8.2%
...
```

## What's in this folder

```
extension/            Load-ready MV3 extension (~124 MB of data)
  manifest.json
  content.js          Detects title, hashes it to a shard, loads only that shard
  styles.css
  meta.json           Dataset metadata (source, ranking, generated date)
  shards/0.json …     256 shard files; each a { title: trails } map (~480 KB each)
pipeline/             Offline pipeline that produced the shards
  download_filter.sh  Download a monthly dump + filter to internal-link edges
  build_keep.py       Pass 1: keep pages with >=1000 onward clicks
  build_adjacency.py  Pass 2: top-10 onward targets + totals per kept page
  gen_trails.py       Pass 3: rank + extend trails, shard by FNV-1a hash
```

## Install / test locally (load unpacked)

1. Open `chrome://extensions`.
2. Turn on **Developer mode** (top-right).
3. Click **Load unpacked** and select the `extension/` folder.
4. Visit almost any popular English article — `/wiki/Mathematics`, `/wiki/Tokyo`,
   `/wiki/Photosynthesis`, `/wiki/Byzantine_Empire`, … The "Popular trails from
   here" box injects at the top of the article body.

Load the **folder**, not the zip — Chrome's "Load unpacked" wants a directory.
After editing files, hit the refresh icon on the extension card, then reload the tab.

Articles with fewer than 1000 monthly onward clicks aren't covered and show nothing
by default (the empty-state note is gated behind `SHOW_EMPTY_STATE` in `content.js`).

## How it works at runtime

The content script reads the article title from the URL, computes
`fnv1a32(title) % 256` to pick one shard, and `fetch`es only that ~480 KB file via
`chrome.runtime.getURL(...)`. So no matter how many pages are covered, each page
view loads a single small file — runtime cost is flat. The hash in `content.js`
and in `pipeline/gen_trails.py` are identical; that's what keeps lookups correct.

## How the data was built

1. **Download + filter** — a monthly `clickstream-enwiki-YYYY-MM.tsv.gz` dump
   (~508 MB), kept only `type == link` rows → ~22.5 M internal article→article edges.
2. **Keep set** (`build_keep.py`) — sum onward clicks per page; keep the ~272 k
   pages with ≥1000 (the long tail below that rests on a handful of clicks and is
   just above the dump's privacy floor of 10).
3. **Adjacency** (`build_adjacency.py`) — for each kept page, its total onward
   clicks + top-10 onward targets.
4. **Trails** (`gen_trails.py`) — rank a page's top onward links by click-share,
   take the top 5, and extend each greedily along its most-popular continuation
   while cumulative path-probability stays above 0.006 (dynamic depth, max 4 hops).
   Shard the result by `fnv1a32(title) % 256`.

## Decisions baked into this build

| Decision | Choice |
|---|---|
| Coverage | All English pages with ≥1000 monthly onward clicks (~272 k) |
| Ranking | Popularity — first-hop click-share |
| Depth | Dynamic: extend while cumulative prob ≥ 0.006, max 4 hops |
| Trails shown | 5 |
| Storage | Fully bundled, sharded static JSON — no DB/server |
| UI placement | Inline box at top of article body |

Note: an earlier prototype used **surprise-adjusted** ranking (down-weighting
lead-section links via the MediaWiki API) on ~100 curated pages. That needs one API
call per page, which doesn't scale to 272 k, so this build uses popularity ranking.
The surprise-adjustment remains a good option for a smaller, curated page set.

## Regenerate / refresh

From a machine with the clickstream dump (needs a few GB of RAM and disk):

```bash
cd pipeline
./download_filter.sh 2026-05     # -> links.tsv
python3 build_keep.py            # -> keep.tsv   (~272k pages)
python3 build_adjacency.py       # -> adj.pkl
python3 gen_trails.py            # -> ../extension/shards/*.json + meta.json
```

Tune coverage by changing `FLOOR` in `build_keep.py` (e.g. 500 → ~432 k pages,
100 → ~1.0 M pages). Then reload the unpacked extension.

## Limitations

- **Popularity ranking** surfaces the most-clicked onward link, which is often the
  most prominent (lead-section) one. The surprise-adjusted variant addresses this
  but doesn't scale to full coverage.
- **Markov-1 noise** compounds past ~2 hops; the dynamic-depth cutoff limits how
  far weak trails extend.
- **Monthly staleness** — evergreen navigation, not breaking news.
- Data source: English Wikipedia Clickstream, dumps.wikimedia.org.

## License & disclaimer

Code is MIT-licensed (see `LICENSE`). The bundled trail data is derived from the
**Wikipedia Clickstream** dataset, released by the Wikimedia Foundation into the
public domain under **CC0**.

**Wikiwalk is unofficial** and is not affiliated with, authorized by, or
endorsed by the Wikimedia Foundation. "Wikipedia" is a trademark of the Wikimedia
Foundation.

It collects no data and makes no network requests — see `PRIVACY.md`. Store
listing copy and form answers are in `STORE_LISTING.md`.

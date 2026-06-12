/* Wikiwalk — content script (sharded)
 * Detects the current article, loads only the one precomputed shard that could
 * contain it (selected by an FNV-1a hash of the title that matches the build),
 * and injects a ranked list of onward "trails" near the top of the article body.
 * All data is bundled in the extension — no network calls beyond local files.
 */
(function () {
  "use strict";

  const NSHARDS = 256;
  const SHOW_EMPTY_STATE = false; // show a muted note on covered-namespace articles with no data
  const shardCache = {};          // id -> parsed shard map (in-memory, per page load)
  let metaCache = null;

  // FNV-1a 32-bit over UTF-8 bytes — MUST match pipeline/gen_trails.py
  function fnv1a(str) {
    const bytes = new TextEncoder().encode(str);
    let h = 0x811c9dc5;
    for (let i = 0; i < bytes.length; i++) {
      h ^= bytes[i];
      h = Math.imul(h, 0x01000193) >>> 0;
    }
    return h >>> 0;
  }

  function currentTitle() {
    const m = location.pathname.match(/\/wiki\/(.+)$/);
    if (!m) return null;
    let t = m[1];
    try { t = decodeURIComponent(t); } catch (e) { /* keep raw */ }
    return t.split("#")[0];
  }

  function isArticle(title) {
    if (!title) return false;
    const NS = ["Talk", "User", "Wikipedia", "File", "MediaWiki", "Template",
      "Help", "Category", "Portal", "Draft", "Special", "Module"];
    const colon = title.indexOf(":");
    if (colon > 0 && NS.includes(title.slice(0, colon).replace(/ /g, "_"))) return false;
    return true;
  }

  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function nodeLink(title, isOrigin) {
    const a = el("a", isOrigin ? "wt-node wt-origin" : "wt-node", title.replace(/_/g, " "));
    a.href = "/wiki/" + encodeURIComponent(title);
    a.title = title.replace(/_/g, " ");
    return a;
  }

  function renderBox(meta, trails) {
    const box = el("div", "wt-box");
    box.setAttribute("data-wt", "1");

    const head = el("div", "wt-head");
    head.appendChild(el("span", "wt-title", "Popular trails from here"));
    const info = el("span", "wt-info", "i");
    info.title = "Where readers go next from this article, by share of onward link-clicks.\n" +
      "Source: " + (meta ? meta.source : "Wikipedia Clickstream");
    head.appendChild(info);
    const collapse = el("button", "wt-collapse", "–");
    collapse.title = "Hide / show";
    head.appendChild(collapse);
    box.appendChild(head);

    const body = el("div", "wt-body");
    if (!trails || trails.length === 0) {
      body.appendChild(el("div", "wt-empty", "Not enough navigation data for this article yet."));
    } else {
      trails.forEach(function (tr, i) {
        const row = el("div", "wt-trail");
        row.appendChild(el("span", "wt-rank", (i + 1) + "."));
        const route = el("span", "wt-route");
        tr.trail.forEach(function (n, j) {
          if (j > 0) route.appendChild(el("span", "wt-arrow", "→"));
          route.appendChild(nodeLink(n, j === 0));
        });
        row.appendChild(route);
        const wb = el("span", "wt-weight", (tr.weight * 100).toFixed(1) + "%");
        wb.title = "Share of onward link-clicks taking the first hop";
        row.appendChild(wb);
        body.appendChild(row);
      });
    }
    box.appendChild(body);

    const foot = el("div", "wt-foot",
      (meta ? meta.source + " · generated " + meta.generated : "Wikipedia Clickstream"));
    box.appendChild(foot);
    box.appendChild(el("div", "wt-foot",
      "Unofficial — not affiliated with or endorsed by the Wikimedia Foundation. Data: Wikipedia Clickstream (CC0)."));

    collapse.addEventListener("click", function () {
      const hidden = body.classList.toggle("wt-hidden");
      foot.classList.toggle("wt-hidden", hidden);
      collapse.textContent = hidden ? "+" : "–";
    });
    return box;
  }

  function injectionPoint() {
    return document.querySelector(".mw-parser-output") ||
      document.getElementById("mw-content-text");
  }

  function getJSON(path) {
    return fetch(chrome.runtime.getURL(path)).then(function (r) {
      if (!r.ok) throw new Error(path + " " + r.status);
      return r.json();
    });
  }

  function run() {
    if (document.querySelector('[data-wt="1"]')) return;
    const title = currentTitle();
    if (!isArticle(title)) return;

    const shardId = fnv1a(title) % NSHARDS;
    Promise.all([
      getJSON("shards/" + shardId + ".json"),
      (metaCache ? Promise.resolve(metaCache) : getJSON("meta.json").then(function (m) {
        metaCache = (m && m._meta) || m; return metaCache;
      }).catch(function () { return null; }))
    ]).then(function (res) {
      const shard = res[0], meta = res[1];
      shardCache[shardId] = shard;
      const trails = shard[title];
      if (!trails && !SHOW_EMPTY_STATE) return;
      const target = injectionPoint();
      if (target) target.insertBefore(renderBox(meta, trails || []), target.firstChild);
    }).catch(function (e) { /* fail silently */ });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else {
    run();
  }
})();

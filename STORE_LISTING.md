# Chrome Web Store listing — copy & form answers

Paste these into the Web Store developer dashboard when you create the item.

---

## Name
Wikiwalk

> Note: "Wikiwalk" deliberately avoids the Wikimedia "Wikipedia" trademark while
> still signaling the purpose ("wiki" + "walk", a known term for browsing wiki
> links). The listing and the extension still state it is unofficial and not
> affiliated with or endorsed by the Wikimedia Foundation.

## Category
Education (alternatively: Productivity)

## Short description (≤132 characters)
See where other readers go next. Popular onward reading trails on English
Wikipedia articles. Unofficial.

## Detailed description

Ever finish a Wikipedia article and wonder where to go next? Wikiwalk
shows you the paths other readers actually take onward from the page you're on —
a short, ranked list of multi-hop "trails," like worn hiking routes from a
trailhead.

On nearly any popular English Wikipedia article, a small "Popular trails from
here" box appears at the top, listing the most-traveled routes onward, each with
the share of readers who take it. Click any step to jump there.

How it works:
• Built from the public Wikipedia Clickstream dataset (aggregate, anonymized
  reader navigation published by Wikimedia).
• Trails are precomputed and bundled inside the extension — it works entirely
  offline and makes no network requests.
• Covers ~272,000 of the most-visited English Wikipedia articles.

Privacy: Wikiwalk collects no data, has no analytics or tracking, and
sends nothing anywhere. The article title never leaves your browser.

Unofficial — not affiliated with or endorsed by the Wikimedia Foundation. Data:
Wikipedia Clickstream (CC0 public domain).

## Single purpose (required field)
Display a ranked list of popular onward navigation paths ("trails") on English
Wikipedia article pages, computed from the public Wikipedia Clickstream dataset.

## Permission justifications

- Content script on wikipedia.org article pages: needed to read the title of the
  article being viewed and to inject the trails panel into the page. This is the
  only host the extension runs on.
- web_accessible_resources (bundled JSON shards): the extension's precomputed
  trail data ships as local files; the content script loads the one relevant file
  to render the panel. No remote resources are used.

The extension requests no other permissions: no history, tabs, storage, host
access beyond Wikipedia, cookies, or remote code.

## Data usage disclosures (form checkboxes)
- Does this item collect or use user data? **No.**
- Personally identifiable information: No
- Health, financial, authentication, personal communications, location, web
  history, user activity, website content: **None collected.**
- Privacy policy URL: (host PRIVACY.md somewhere public — e.g. a GitHub repo —
  and paste the URL here)

## Screenshots needed (at least one)
- 1280×800 PNG. Suggested: a Wikipedia article (e.g. Byzantine Empire or
  Mathematics) with the "Popular trails from here" box visible at the top.

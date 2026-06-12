# Privacy Policy — Wikiwalk

**Effective date:** June 12, 2026

Wikiwalk is a browser extension that displays popular onward reading
"trails" on English Wikipedia articles.

## What data we collect

**None.** Wikiwalk does not collect, store, transmit, sell, or share any
user data.

## How it works

All of the extension's data — the precomputed trails — is bundled inside the
extension package and read from local files only. Specifically, the extension:

- Reads the title of the Wikipedia article you are currently viewing, from the
  page URL, purely to look up trails for that page.
- Loads a matching data file that ships inside the extension.
- Injects a panel into the page to display the result.

The extension makes **no network requests**. It contacts no servers (ours or
anyone else's), uses no analytics, no cookies, no tracking, and no remote code.
The article title never leaves your browser.

## Permissions

The extension runs a content script on `*.wikipedia.org` article pages so it can
read the current article title and inject its panel. It requests no other
permissions, no host access beyond Wikipedia, and no access to your browsing
history, accounts, or files.

## Changes

If this policy changes, the updated version will be published with a new effective
date.

## Contact

Questions or concerns: please open an issue at
https://github.com/akestur/wikiwalk/issues

#!/usr/bin/env bash
# Download the latest English clickstream dump and filter to internal-link edges.
# Usage: ./download_filter.sh 2026-05
set -euo pipefail
MONTH="${1:?usage: download_filter.sh YYYY-MM}"
URL="https://dumps.wikimedia.org/other/clickstream/${MONTH}/clickstream-enwiki-${MONTH}.tsv.gz"
echo "downloading $URL"
curl -C - -o enwiki.tsv.gz "$URL"
echo "filtering type==link -> links.tsv"
gzip -dc enwiki.tsv.gz | awk -F'\t' '$3=="link"{print $1"\t"$2"\t"$4}' > links.tsv
wc -l links.tsv

#!/bin/bash
# Copy the pinned Lasso paper and its retrieval record to DAN51SSD and verify the copy. Overwrites and deletes nothing.
set -euo pipefail
SRC="$HOME/rlt-archive/rlt-lasso-001a-paper"
VOL="/Volumes/DAN51SSD"
DST="$VOL/rlt-archive/rlt-lasso-001a-paper"
SUMS="034efda709300ecf735a7830e860439569aade55189e936bd59f4d1cbf02d479"
stop() { echo "STOP: $1"; exit 1; }
mount | grep -F " on $VOL (" > /dev/null || stop "DAN51SSD is not mounted"
[ ! -e "$DST" ] || stop "$DST already exists"
cd "$SRC" || stop "source folder is missing"
[ "$(shasum -a 256 SHA256SUMS | cut -d ' ' -f 1)" = "$SUMS" ] || stop "checksum list differs from the recorded one"
shasum -a 256 -c SHA256SUMS || stop "source files do not match"
mkdir -p "$DST"
cp -X lasso.pdf RETRIEVAL.json retrieval-headers.txt SHA256SUMS "$DST/"
sync
cd "$DST"
[ "$(shasum -a 256 SHA256SUMS | cut -d ' ' -f 1)" = "$SUMS" ] || stop "copied checksum list differs"
shasum -a 256 -c SHA256SUMS || stop "copied files do not match"
echo "PASS: copied and verified at $DST"

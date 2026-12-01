#!/usr/bin/env bash
# Builds the signed F-Droid repo into _site/ (served by GitHub Pages).
# Needs: fdroidserver, apksigner/aapt (Android build-tools) and Java on PATH,
# keystore.p12 in the repo root, FDROID_KEYSTORE_PASS and FDROID_KEY_PASS.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${FDROID_KEYSTORE_PASS:?}" "${FDROID_KEY_PASS:?}"
test -s keystore.p12 || { echo "keystore.p12 missing" >&2; exit 1; }
chmod 600 config.yml keystore.p12
python3 scripts/fetch_apks.py
fdroid update
rm -rf _site && mkdir -p _site
cp -r repo _site/repo
rm -f _site/repo/*.apk.part
cp site/index.html site/fdroid-qr.png _site/
touch _site/.nojekyll
ls -l _site/repo

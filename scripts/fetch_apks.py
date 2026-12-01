#!/usr/bin/env python3
"""Download the APKs of the latest stable Velta releases into repo/.

Only published, non-draft, non-prerelease releases of pbuzdin/velta count,
and only the versioned main APK (Velta-<x.y.z>-arm64.apk). The stable-named
copy (Velta-android-arm64.apk) and test or side-by-side builds are skipped.
Each release body becomes the "What's new" text for that versionCode.
"""
import json, os, re, sys, urllib.request

SRC = os.environ.get("VELTA_REPO", "pbuzdin/velta")
KEEP = int(os.environ.get("KEEP_VERSIONS", "3"))
APK_RE = re.compile(r"^Velta-(\d+)\.(\d+)\.(\d+)-arm64\.apk$")
TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
OUT = "repo"
CHANGELOGS = "metadata/org.velta/en-US/changelogs"


def get(url, accept="application/vnd.github+json"):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "velta-fdroid"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and url.startswith("https://api.github.com/"):
        req.add_header("Authorization", f"Bearer {tok}")
    return urllib.request.urlopen(req, timeout=300)


def version_code(major, minor, patch):
    # Same scheme as the Tauri build: 1.5.8 -> 1005008.
    return major * 1_000_000 + minor * 1_000 + patch


def changelog(body):
    """Release notes as plain text, trimmed to F-Droid's 500-char limit."""
    lines = []
    for line in (body or "").splitlines():
        if line.startswith("## "):
            if lines:
                break  # per-platform install notes follow the changelog
            continue  # the "What's changed in ..." title
        if line.startswith(("Thanks to", "Full changelog")):
            continue
        line = re.sub(r"^###\s+(.*)", r"\1:", line)
        line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
        line = re.sub(r"[*`]", "", line)
        if re.fullmatch(r"- \w+(\(.*\))?:\s*", line):
            continue  # empty conventional-commit stub
        lines.append(line.rstrip())
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    if len(text) > 500:
        text = text[:490].rsplit("\n", 1)[0].rstrip() + "\n…"
    return text + "\n" if text else ""


def main():
    releases = json.load(get(f"https://api.github.com/repos/{SRC}/releases?per_page=30"))
    picked = []
    for rel in releases:
        if rel.get("draft") or rel.get("prerelease"):
            continue
        m = TAG_RE.match(rel.get("tag_name", ""))
        if not m:
            continue
        ver = ".".join(m.groups())
        asset = next((a for a in rel.get("assets", [])
                      if APK_RE.match(a["name"]) and a["name"] == f"Velta-{ver}-arm64.apk"), None)
        if not asset:
            print(f"skip {rel['tag_name']}: no Velta-{ver}-arm64.apk", file=sys.stderr)
            continue
        picked.append((tuple(map(int, m.groups())), rel, asset))
    picked.sort(key=lambda p: p[0], reverse=True)
    picked = picked[:KEEP]
    if not picked:
        sys.exit("no stable release with an APK found")

    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CHANGELOGS, exist_ok=True)
    for ver, rel, asset in picked:
        dest = os.path.join(OUT, asset["name"])
        if not (os.path.exists(dest) and os.path.getsize(dest) == asset["size"]):
            print(f"download {asset['name']} ({asset['size']} bytes)")
            with get(asset["browser_download_url"], "application/octet-stream") as r, open(dest + ".part", "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            if os.path.getsize(dest + ".part") != asset["size"]:
                sys.exit(f"{asset['name']}: size mismatch")
            os.replace(dest + ".part", dest)
        note = changelog(rel.get("body"))
        if note:
            with open(os.path.join(CHANGELOGS, f"{version_code(*ver)}.txt"), "w") as f:
                f.write(note)
        print(f"keep v{'.'.join(map(str, ver))} -> {dest}")
    keep = {a["name"] for _, _, a in picked}
    for name in os.listdir(OUT):
        if name.endswith(".apk") and name not in keep:
            print(f"drop old {name}")
            os.remove(os.path.join(OUT, name))


if __name__ == "__main__":
    main()

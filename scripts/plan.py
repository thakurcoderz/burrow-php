"""Decide what the Build PHP workflow builds: for each minor version, the
newest patch release on php.net and the SHA-256 php.net publishes for its
.tar.xz source, crossed with each platform, minus what is already published.

    python3 scripts/plan.py <minors JSON> <os list> <force> <published.txt>

published.txt has one release asset name per line. Prints one JSON object:
{"include": [...], "summary": "..."}; the build job verifies the downloaded
source against each entry's sha256.
"""
import json
import sys
import urllib.request

TARGETS = [
    # Ubuntu 22.04 (glibc 2.35): the oldest system Burrow supports.
    {"runner": "ubuntu-22.04", "os": "linux", "arch": "x86_64"},
    {"runner": "ubuntu-22.04-arm", "os": "linux", "arch": "aarch64"},
    {"runner": "macos-latest", "os": "macos", "arch": "aarch64"},
]


def release(minor):
    url = f"https://www.php.net/releases/?json&version={minor}"
    with urllib.request.urlopen(url, timeout=30) as r:
        info = json.load(r)
    version = info.get("version", "")
    if not version.startswith(minor + "."):
        sys.exit(f"php.net has no release for {minor}: {info}")
    name = f"php-{version}.tar.xz"
    sha = next((s.get("sha256") for s in info.get("source", []) if s.get("filename") == name), None)
    if not sha or len(sha) != 64:
        sys.exit(f"php.net publishes no SHA-256 for {name}")
    return version, sha, "security" in info.get("tags", [])


def main():
    minors = json.loads(sys.argv[1])
    oses = {o.strip() for o in sys.argv[2].split(",") if o.strip()}
    force = sys.argv[3] == "true"
    with open(sys.argv[4]) as f:
        published = {line.strip() for line in f if line.strip()}

    include, lines = [], []
    for minor in minors:
        version, sha, security = release(minor)
        tag = " (security)" if security else ""
        for t in TARGETS:
            platform = f"{t['os']}-{t['arch']}"
            if t["os"] not in oses:
                continue
            if not force and f"php-{version}-cli-{platform}.tar.gz" in published:
                continue
            include.append({**t, "minor": minor, "version": version, "sha256": sha, "security": security})
            lines.append(f"- build PHP {version}{tag} for {platform}")
        if not any(e["version"] == version for e in include):
            lines.append(f"- PHP {version}{tag}: published")
    print(json.dumps({"include": include, "summary": "\n".join(lines)}))


main()

"""Fail when the quickstart doesn't point at the newest Genai4E release.

Every place that pins a release must name the same version, and that version must be the newest
stable chart on oci://ghcr.io/genai4e-dev/charts/genai4e. Run by .github/workflows/release-pins.yml
on pull requests and every day, so a new platform release shows up here as a failed check.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = "genai4e-dev/charts/genai4e"
PINS = {
    "quickstart/kubernetes/README.md": r"charts/genai4e --version (\d+\.\d+\.\d+)",
    "quickstart/kubernetes/windows.md": r"charts/genai4e --version (\d+\.\d+\.\d+)",
    "quickstart/kubernetes/macos.md": r"charts/genai4e --version (\d+\.\d+\.\d+)",
    "quickstart/kubernetes/linux.md": r"charts/genai4e --version (\d+\.\d+\.\d+)",
    "quickstart/kubernetes/cloud.md": r"charts/genai4e --version (\d+\.\d+\.\d+)",
    "quickstart/laptop/compose.yaml": r"GENAI4E_VERSION:-(\d+\.\d+\.\d+)",
    "quickstart/laptop/.env.example": r"GENAI4E_VERSION=(\d+\.\d+\.\d+)",
}


def pinned() -> dict[str, set[str]]:
    found = {}
    for path, pattern in PINS.items():
        versions = set(re.findall(pattern, (ROOT / path).read_text(encoding="utf-8")))
        if not versions:
            sys.exit(f"{path}: no pinned version found (pattern {pattern!r}); update this script")
        found[path] = versions
    return found


def newest_release() -> str:
    def get(url: str, token: str | None = None) -> dict:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"} if token else {})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)

    token = get(f"https://ghcr.io/token?scope=repository:{REPO}:pull")["token"]
    tags = get(f"https://ghcr.io/v2/{REPO}/tags/list?n=1000", token)["tags"]
    stable = [t for t in tags if re.fullmatch(r"\d+\.\d+\.\d+", t)]
    return max(stable, key=lambda t: tuple(int(p) for p in t.split(".")))


def main() -> None:
    found = pinned()
    versions = set().union(*found.values())
    for path, vs in found.items():
        print(f"{path}: {', '.join(sorted(vs))}")
    if len(versions) > 1:
        sys.exit(f"The quickstart pins different releases: {', '.join(sorted(versions))}. Use one.")
    (version,) = versions
    latest = newest_release()
    print(f"newest release on ghcr.io: {latest}")
    if version != latest:
        sys.exit(
            f"The quickstart pins {version}, but {latest} is released. Update every pin above to "
            f"{latest} and the docs for what changed (platform repo: git log v{version}..v{latest})."
        )
    print("The quickstart points at the newest release.")


if __name__ == "__main__":
    main()

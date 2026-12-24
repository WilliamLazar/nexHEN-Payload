"""Refresh the PLK catalog from GitHub's latest official nexHEN release JSON."""

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://github.com/ItsJokerZz/nexHEN"
FILENAME = "nexHEN-PS5.elf"
MAX_SIZE = 512 * 1024 * 1024
START = "<!-- release:start -->"
END = "<!-- release:end -->"


class ReleaseRedirect(HTTPRedirectHandler):
    """Only follow HTTPS redirects to GitHub's release storage."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if target.scheme != "https" or target.netloc not in {
            "github.com", "release-assets.githubusercontent.com",
            "objects.githubusercontent.com", "github-releases.githubusercontent.com",
        }:
            raise ValueError("Unexpected release download redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def asset_digest(url: str, size: int) -> str:
    """Read the asset into a hash without saving or running it."""
    request = Request(url, headers={"User-Agent": "nexHEN-Payload catalog updater"})
    digest = hashlib.sha256()
    count = 0
    with build_opener(ReleaseRedirect()).open(request, timeout=60) as response:
        if response.status != 200:
            raise ValueError("Expected a complete release file")
        while chunk := response.read(128 * 1024):
            if count == 0 and not chunk.startswith(b"\x7fELF"):
                raise ValueError("Expected an ELF download")
            count += len(chunk)
            if count > size:
                raise ValueError("Download exceeds the published size")
            digest.update(chunk)
    if count != size:
        raise ValueError("Incomplete release download")
    return digest.hexdigest()


def version(tag: str) -> tuple[int, ...]:
    # Keep the tag as published for the URL. Compare v1.10 and v1.9 numerically.
    if not re.fullmatch(r"v?[0-9]+(?:\.[0-9]+)+", tag) or len(tag) > 63:
        raise ValueError("Unexpected stable release tag")
    return tuple(map(int, tag.removeprefix("v").split(".")))


def update(root: Path, release: dict, fetch_asset=asset_digest) -> bool:
    if release["draft"] is not False or release["prerelease"] is not False:
        return False

    manifest = root / "payloads.json"
    readme = root / "README.md"
    catalog = json.loads(manifest.read_text(encoding="utf-8"))
    entry, = catalog["payloads"]
    if entry["id"] != "nexhen-ps5" or entry["source"] != UPSTREAM:
        raise ValueError("Unexpected catalog entry")

    tag = release["tag_name"]
    if version(tag) < version(entry["version"]):
        return False
    page = f"{UPSTREAM}/releases/tag/{tag}"
    url = f"{UPSTREAM}/releases/download/{tag}/{FILENAME}"
    assets = [a for a in release["assets"] if a["name"] == FILENAME]
    if release["html_url"] != page or len(assets) != 1:
        raise ValueError("Expected one official nexHEN PS5 asset")
    asset = assets[0]
    if asset["state"] != "uploaded" or asset["browser_download_url"] != url:
        raise ValueError("Unexpected PS5 asset state or URL")
    size = asset["size"]
    if type(size) is not int or not 0 < size <= MAX_SIZE:
        raise ValueError("Invalid PS5 asset size")
    digest = asset.get("digest") or ""
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise ValueError("Missing or invalid GitHub SHA-256")
    checksum = digest.removeprefix("sha256:")
    published = datetime.fromisoformat(release["published_at"].replace("Z", "+00:00"))
    if published.tzinfo is None:
        raise ValueError("Expected a timestamp with a timezone")
    date = published.astimezone(timezone.utc).date().isoformat()

    text = readme.read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) >= text.index(END):
        raise ValueError("Missing or ambiguous README release table")
    table = f"""| Field | Value |
| --- | --- |
| Stable version | [{tag}]({page}) |
| Published | {date} |
| PS5 file | [`{FILENAME}`]({url}) |
| Size | {size:,} bytes |
| SHA-256 | `{checksum}` |"""
    new_text = text.split(START)[0] + f"{START}\n\n{table}\n\n{END}" + text.split(END)[1]
    updated = dict(entry, version=tag, filename=FILENAME, url=url,
                   last_update=date, checksum=checksum)
    if entry == updated and text == new_text:
        return False
    if fetch_asset(url, size) != checksum:
        raise ValueError("Downloaded PS5 file does not match GitHub's SHA-256")

    catalog["payloads"] = [updated]
    manifest.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    readme.write_text(new_text, encoding="utf-8")
    return True


if __name__ == "__main__":
    if update(ROOT, json.load(sys.stdin)):
        print("Verified the PS5 asset and updated the catalog and release table.")
    else:
        print("No catalog update needed.")

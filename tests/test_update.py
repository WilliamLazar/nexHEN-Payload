"""Offline checks for the release updater. No release files are downloaded."""

import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from scripts.update import asset_digest, update


PROJECT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://github.com/ItsJokerZz/nexHEN/releases"
SHA = "ab" * 32


def release(tag="v1.10"):
    def asset(platform):
        name = f"nexHEN-{platform}.elf"
        return {
            "name": name, "state": "uploaded", "size": 2108872,
            "digest": "sha256:" + SHA,
            "browser_download_url": f"{UPSTREAM}/download/{tag}/{name}",
        }

    return {
        "name": f"nexHEN {tag}", "tag_name": tag, "html_url": f"{UPSTREAM}/tag/{tag}",
        "prerelease": False, "draft": False, "published_at": "2026-12-13T10:00:00Z",
        "assets": [asset("PS4"), asset("PS5")],
    }


class UpdateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.manifest = self.root / "payloads.json"
        self.readme = self.root / "README.md"
        self.catalog = json.loads((PROJECT / "payloads.json").read_text(encoding="utf-8"))
        self.catalog["payloads"][0].update(
            version="v1.9", last_update="2026-11-01", checksum="cd" * 32,
            url=f"{UPSTREAM}/download/v1.9/nexHEN-PS5.elf",
        )
        self.manifest.write_text(json.dumps(self.catalog, indent=2) + "\n", encoding="utf-8")
        template = (PROJECT / "README.md").read_text(encoding="utf-8")
        self.before, rest = template.split("<!-- release:start -->")
        _, self.after = rest.split("<!-- release:end -->")
        self.readme.write_text(
            self.before + "<!-- release:start -->\n| Stable version | v1.9 |\n"
            "<!-- release:end -->" + self.after, encoding="utf-8",
        )

    def snapshot(self):
        return self.manifest.read_bytes(), self.readme.read_bytes()

    def test_numeric_upgrade_and_rerun(self):
        data = release()
        ps5 = data["assets"][1]
        fetch = Mock(return_value=SHA)
        self.assertTrue(update(self.root, data, fetch))
        fetch.assert_called_once_with(ps5["browser_download_url"], ps5["size"])
        self.catalog["payloads"][0].update(
            version="v1.10", last_update="2026-12-13", checksum=SHA,
            url=ps5["browser_download_url"],
        )
        self.assertEqual(json.loads(self.manifest.read_bytes()), self.catalog)
        before, rest = self.readme.read_text(encoding="utf-8").split("<!-- release:start -->")
        table, after = rest.split("<!-- release:end -->")
        self.assertEqual((before, after), (self.before, self.after))
        for text in (data["html_url"], ps5["browser_download_url"], SHA, "2026-12-13"):
            self.assertIn(text, table)
        self.assertNotIn("v1.9", table)
        saved = self.snapshot()
        self.assertFalse(update(self.root, data, fetch))
        fetch.assert_called_once()
        self.assertEqual(self.snapshot(), saved)

    def test_same_tag_replacement_is_verified(self):
        data = release("v1.9")
        fetch = Mock(return_value=SHA)
        self.assertTrue(update(self.root, data, fetch))
        fetch.assert_called_once()
        self.assertEqual(json.loads(self.manifest.read_bytes())["payloads"][0]["checksum"], SHA)

    def test_skip_drafts_prereleases_and_older_versions(self):
        saved = self.snapshot()
        fetch = Mock()
        for data in (dict(release(), draft=True), dict(release(), prerelease=True), release("v1.8")):
            with self.subTest(tag=data["tag_name"], draft=data["draft"]):
                self.assertFalse(update(self.root, data, fetch))
                self.assertEqual(self.snapshot(), saved)
        fetch.assert_not_called()

    def test_invalid_assets_leave_files_untouched(self):
        saved = self.snapshot()
        ps4, ps5 = release()["assets"]
        for reason, assets in {
            "missing PS5": [ps4],
            "ambiguous PS5": [ps5, ps5.copy()],
            "incomplete upload": [dict(ps5, state="starter")],
            "too large": [dict(ps5, size=512 * 1024**2 + 1)],
            "missing digest": [dict(ps5, digest=None)],
            "unsafe URL": [dict(ps5, browser_download_url="https://example.org/nexHEN-PS5.elf")],
            "invalid digest": [dict(ps5, digest="sha256:" + "z" * 64)],
        }.items():
            with self.subTest(reason=reason):
                fetch = Mock(return_value=SHA)
                with self.assertRaises(ValueError):
                    update(self.root, dict(release(), assets=assets), fetch)
                fetch.assert_not_called()
                self.assertEqual(self.snapshot(), saved)

    def test_hash_mismatch_leaves_files_untouched(self):
        saved = self.snapshot()
        fetch = Mock(return_value="ef" * 32)
        with self.assertRaises(ValueError):
            update(self.root, release(), fetch)
        fetch.assert_called_once()
        self.assertEqual(self.snapshot(), saved)

    @patch("scripts.update.build_opener")
    def test_stream_checks(self, opener):
        url = release()["assets"][1]["browser_download_url"]
        data = b"\x7fELF" + bytes(150000)
        for body in (data, data[:-1], data + b"x", b"HTML" + data[4:]):
            with self.subTest(length=len(body), header=body[:4]):
                response = io.BytesIO(body)
                response.status = 200
                opener.return_value.open.return_value = response
                if body == data:
                    self.assertEqual(asset_digest(url, len(data)), hashlib.sha256(data).hexdigest())
                else:
                    with self.assertRaises(ValueError):
                        asset_digest(url, len(data))

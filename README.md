# nexHEN for PS5

<img align="right" src="assets/nexhen.png" alt="nexHEN logo" width="64" height="64">

This custom source for [PLK’s PS5 Payload Manager](https://github.com/itsPLK/ps5-payload-manager) lists one payload, **nexHEN for PS5**. The manager downloads the ELF directly from [ItsJokerZz/nexHEN](https://github.com/ItsJokerZz/nexHEN) and loads the official nexHEN icon from [icons.json](icons.json).

## Add the source

1. Open **Settings → Manage Sources → Add Source**.
2. Paste the following URL and select **Add**.

```text
https://raw.githubusercontent.com/WilliamLazar/nexHEN-Payload/main/payloads.json
```

Look for **nexHEN for PS5** in your sources. The catalog contains one entry named **nexHEN**.

If the default icon still appears, select **Settings → Repository Cache → Clear Cache** to reload the catalog and its icon.

## Current release

<!-- release:start -->

| Field | Value |
| --- | --- |
| Stable version | [v1.50](https://github.com/ItsJokerZz/nexHEN/releases/tag/v1.50) |
| Published | 2026-12-25 |
| PS5 file | [`nexHEN-PS5.elf`](https://github.com/ItsJokerZz/nexHEN/releases/download/v1.50/nexHEN-PS5.elf) |
| Size | 2,338,304 bytes |
| SHA-256 | `90696a2dbda2ba57f0bdc970d88da053cec2b0da5e3f30972ebf9c6ad87caf04` |

<!-- release:end -->

The SHA-256 calculated from the downloaded file matches GitHub’s release digest. Payload Manager checks the download against the checksum in [payloads.json](payloads.json). This verifies file integrity. Check the [upstream documentation](https://github.com/ItsJokerZz/nexHEN#getting-started) for console requirements.

## Automatic updates

The [GitHub Actions workflow](https://github.com/WilliamLazar/nexHEN-Payload/actions/workflows/update-nexhen.yml) checks the [latest stable release](https://github.com/ItsJokerZz/nexHEN/releases/latest) hourly, at 17 minutes past the hour. The repository owner can also select **Run workflow** on `main`.

For a new release or a replaced PS5 file, the updater streams `nexHEN-PS5.elf` and checks its format, size and SHA-256 against GitHub’s metadata. It skips drafts, prereleases and older versions. If verification fails, the last verified entry stays in place. A successful update commits the catalog and release table together, keeping the same source URL, icon and payload ID.

Open **Get Payloads → Refresh Repository** to check for a new version. You choose when to install it on your PS5.

GitHub can delay scheduled checks and [disables schedules after 60 days of repository inactivity](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule). If that happens, open **Actions → Update nexHEN for PS5 → Enable workflow**.

## Credits

- [**itsPLK**](https://github.com/itsPLK) created [PS5 Payload Manager](https://github.com/itsPLK/ps5-payload-manager) and documented its [custom repository format](https://github.com/itsPLK/ps5-payload-manager/blob/main/CUSTOM_REPOSITORIES.md).
- [**ItsJokerZz**](https://github.com/ItsJokerZz) created [nexHEN](https://github.com/ItsJokerZz/nexHEN) and publishes the [official releases](https://github.com/ItsJokerZz/nexHEN/releases).

The [original nexHEN icon](https://github.com/ItsJokerZz/nexHEN/blob/v1.10/source/bootstrapper/assets/images/logo_sicon.png) © 2026 ItsJokerZz is included unchanged under the [GNU GPL v3.0 or later](assets/GPL-3.0-or-later.txt). See the [upstream license notice](https://github.com/ItsJokerZz/nexHEN/blob/v1.10/REUSE.toml).

This community catalog is maintained independently of both projects.

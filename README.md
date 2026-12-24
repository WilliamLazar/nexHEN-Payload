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

## Pinned release

| Field | Value |
| --- | --- |
| Stable version | [v1.10](https://github.com/ItsJokerZz/nexHEN/releases/tag/v1.10) |
| Published | 2026-12-13 |
| PS5 file | [`nexHEN-PS5.elf`](https://github.com/ItsJokerZz/nexHEN/releases/download/v1.10/nexHEN-PS5.elf) |
| Size | 2,108,872 bytes |
| SHA-256 | `7ca88ac3bb30e45476188df820c33b652bb245baf06f8c910ea5a714c26e131b` |

The SHA-256 calculated from the downloaded file matches GitHub’s release digest. Payload Manager checks the download against the checksum in [payloads.json](payloads.json). This verifies file integrity. Check the [upstream documentation](https://github.com/ItsJokerZz/nexHEN#getting-started) for console requirements.

## Updating the catalog

The catalog pins a specific release. It does not automatically follow new releases. For each update, select the PS5 ELF from the [latest stable release](https://github.com/ItsJokerZz/nexHEN/releases/latest) and verify its SHA-256 against GitHub’s asset digest. Update the release fields and this table together. Keep the ID `nexhen-ps5` unchanged so favorites and autoload settings carry over.

## Credits

- [**itsPLK**](https://github.com/itsPLK) created [PS5 Payload Manager](https://github.com/itsPLK/ps5-payload-manager) and documented its [custom repository format](https://github.com/itsPLK/ps5-payload-manager/blob/main/CUSTOM_REPOSITORIES.md).
- [**ItsJokerZz**](https://github.com/ItsJokerZz) created [nexHEN](https://github.com/ItsJokerZz/nexHEN) and publishes the [official releases](https://github.com/ItsJokerZz/nexHEN/releases).

The [original nexHEN icon](https://github.com/ItsJokerZz/nexHEN/blob/v1.10/source/bootstrapper/assets/images/logo_sicon.png) © 2026 ItsJokerZz is included unchanged under the [GNU GPL v3.0 or later](assets/GPL-3.0-or-later.txt). See the [upstream license notice](https://github.com/ItsJokerZz/nexHEN/blob/v1.10/REUSE.toml).

This community catalog is maintained independently of both projects.

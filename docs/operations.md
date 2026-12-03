# Event operations and recovery

Open **Tritone Event Mode** for touch-sized buttons to media, X32, sync and display switching. It does not change audio routing or start playback automatically. Videos and Images refer to `~/Media/Tritone/Local/Videos` and `Images`; Event Media shows both local and cloud content. Large X32 dialogs still need HDMI. Sync uses the existing service and configured rclone source; Health Check shows its result. An inactive one-shot sync with Result=success is normal, not a continuously running service.

**Tritone Health Check** collects bounded read-only checks. Export writes a private JSON file in `~/Documents/Tritone Reports`. Network names and local IP addresses are included; passwords, raw journals and configuration contents are not. `ok` describes whether a diagnostic command ran successfully; inspect its value (for example nonzero throttled flags). Unavailable desktop checks from SSH may mean the Wayland environment is missing. The command-line equivalent is `tritone-health --export /path/to/new-report.json`.

## Settings backups

Click **Back Up Settings**, or run `tritone-recovery backup`. Archives are private under `~/Tritone Backups`. Included: labwc, kanshi, panel, PCManFM, VLC/imv preferences, MIME associations, selected Tritone markers, and `~/Media/Tritone/Playlists`. Symlinks are omitted. Backups can contain personal paths/history; keep them private.

Copy these archives to another device: a backup on the same SD card cannot protect against card failure. Actual videos/images, X32 scenes, Wi-Fi profiles, account files and rclone credentials are **not** included. Copy media and X32 scenes separately. Preserve secrets in a separate encrypted backup; never commit them to Git.

Preview first:

```sh
tritone-recovery preview '/path/to/settings-TIMESTAMP.tar.gz'
tritone-recovery restore '/path/to/settings-TIMESTAMP.tar.gz'
```

Restore validates paths, file types, sizes and symlink destinations before writing. It makes a pre-restore archive, then overwrites only listed files; it does not delete newer files. It does not reload or restart the desktop. Arrange logout/login when convenient. An interrupted restore can be retried or recovered from its pre-restore archive. Restore as the desktop user, never with sudo.

## Operations-tool deployment and rollback

From a checkout: `sudo scripts/install-operations /`, then `tritone-desktop` as the logged-in user. No reboot or session restart occurs. Each deployment records old program/launcher files in `/var/backups/tritone-operations/TIMESTAMP/previous` and newly created paths in `created.txt`. From the checkout, preview with `sudo python3 scripts/rollback-operations /var/backups/tritone-operations/TIMESTAMP`, then use the same command with `--apply` to restore previous files and remove only recorded new files. The tool retains current files under `before-rollback` and refuses to apply the same rollback twice. Refresh desktop copies with `tritone-desktop`; remove the two new desktop shortcuts manually if rolling back their first installation. This rollback scope is operations tools only; existing display/branding installers have their own backups.

## Acceptance checklist

Record date, revision and pass/fail for each check; a process running is not physical verification.

- Stylus activates centre and four corners, including window close controls.
- Menu scroll reaches the bottom without closing; onscreen keyboard types into search.
- Video and image open within each display, with accessible controls.
- HDMI unplug leaves a usable SPI desktop; reconnect restores Dell and usable bars.
- Separately approved reboot retains settings and automatically joins home Wi-Fi.
- Health report exports; missing commands report unavailable without hanging.
- Backup, preview and restore pass in an isolated test home before use on real settings.
- Newly built image boots on spare storage; do not overwrite the working card for testing.

A release candidate is not promoted to hardware-verified until these checks are recorded.

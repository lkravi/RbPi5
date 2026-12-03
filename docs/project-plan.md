# Reliability and event workflow plan

1. Acceptance: collect live health evidence; record stylus, scrolling, keyboard, media, cable and reboot checks separately. Never infer physical success from processes. Reboot and desktop interruption require operator approval.
2. Release: version the image, record source revision, base checksum and installed package manifest, publish SHA-256 checksums and release notes. Build on GitHub ARM64 because the Mac lacks free space. Live apt repositories and external downloads mean builds are traceable, not bit-for-bit reproducible. Never flash the working card as part of a build.
3. Health Check: a read-only desktop shortcut and JSON report with network, storage, temperature/voltage, outputs, touch configuration presence and media service state. No credentials or journal/config dumps in exported reports.
4. Event Mode: a compact scrollable launcher for media folders, X32, sync, display modes and health. Keep existing applications and workflows.
5. Recovery: private user-settings/playlists backups, preview before explicit restore, strict archive validation and pre-restore backup; installer records prior program files for rollback. Media, Wi-Fi credentials and rclone secrets require separate secure backups.

Acceptance gates: automated tests, live non-disruptive checks, physical operator checks, approved reboot/network reconnect, HDMI cable fallback, then fresh-image boot on spare storage. An image may be built before all gates pass but must be labelled a release candidate.

## Implementation status

- Implemented: Event Mode, Health Check, recovery tools, image integration, versioned release metadata and package manifest, release notes and operator procedures.
- Automated: 21 tests pass, including recovery roundtrip/pre-restore backup and archive path/link rejection; Python compilation and shell syntax checks pass.
- Live: staged health script ran successfully on the Pi; Raigala connected, HDMI 1920×1200, SPI 320×480 at 30 Hz/transform 90, no undervoltage flags. Event Mode preview was inspected on SPI and adjusted to maximize with a persistent scrollbar.
- Live installation verified on 4 December: operations executables and desktop shortcuts installed; Health Check succeeds and a private settings archive was created. GitHub authentication restored and the release-candidate workflow dispatched.
- Operator confirmation on 4 December: touchscreen taps/window close, menu scrolling, onscreen keyboard typing and Event Mode checks passed (user reported “all good”).
- Image build succeeded: [Actions run 47197190871](https://github.com/lkravi/RbPi5/actions/runs/47197190871), source `0385d4c`, version `0.1.0-rc1`. Artifact `tritone-pi5-official` includes the versioned image and release metadata. Downloaded to `dist/verified-47197190871/release-0.1.0-rc1/`; all five entries in `SHA256SUMS` verified successfully. Image SHA-256: `72bd9431a0965f6688b98eca1a766e61bbde6c924affded1550f7d8376bd8264`.
- Pending: approved reboot/cable tests and fresh-image boot on spare storage. A successful build is not proof of fresh-image hardware behavior.

## 0.1.1-rc1 rebuild

The operator confirmed X32 Emergency Touch works. Permanent installation and matching source checksum were verified, with saved zoom at 60%. At the operator’s request, the obsolete generated local images and 0.1.0-rc1 GitHub artifact were removed before rebuilding. The original vendor base image and verified recovery-card backup are preserved. The earlier 0.1.0-rc1 checksum above is historical; that local release folder is no longer present.

Replacement build succeeded: [Actions run 47227259979](https://github.com/lkravi/RbPi5/actions/runs/47227259979), source `c5de08a476d18f49624083ad3e75fcc82107f9dc`, version `0.1.1-rc1`. Downloaded to `dist/verified-47227259979/release-0.1.1-rc1/`; all five SHA256SUMS entries verified. The manifest confirms Xvfb, x11vnc and GTK-VNC packages. Image SHA-256: `4200f9b80bb1a9cd276c2136e3d18c314da5661603911a3884ca5f11d26e9cbe`. This replaces the removed generated images; no storage was flashed. Fresh-image hardware acceptance remains pending.

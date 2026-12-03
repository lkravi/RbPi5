# Tritone OS 0.1.1-rc1

Adds X32 Emergency Touch: a scrollable 1280×800 private editor desktop with large navigation controls, live −/+ zoom buttons, saved viewer zoom and separate preferences. Normal HDMI X32 remains unchanged. Rendering and saved zoom were checked on SPI. The operator confirmed the emergency mode works; permanent installation, dependency packages and launcher checksum were verified against the source on 4 December. Fresh-image boot testing remains pending.

Official Raspberry Pi OS Trixie ARM64 with MHS3528 SPI DRM display support, calibrated ADS7846 touch mapping, dual display panels, 30 Hz compositor timing workaround, touch menu and onscreen keyboard support. Includes supplied-logo wallpaper and display-aware media viewers.

Adds Event Mode, read-only Health Check/export and private settings backup/preview/restore. Existing X32, AV tools and media synchronization are preserved.

Installed-Pi display configuration survived reboot. Home Wi-Fi recovered and was verified over SSH, but its earlier association failure has no confirmed cause. Post-reboot touch/menu/keyboard and Event Mode interaction were operator-confirmed. Cable fallback, automatic home Wi-Fi reconnection and fresh-image boot acceptance remain pending. This is a release candidate, not a fully hardware-qualified release.

Do not flash the working card to test this artifact. Back up media, scenes and secrets separately before any future reinstall. See operations.md and reboot-check-2026-12-04.md in the source repository.

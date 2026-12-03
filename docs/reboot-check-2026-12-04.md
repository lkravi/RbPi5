# Installed-Pi reboot check — 4 December 2026

A reboot was explicitly authorized after the display, branding and media changes. The desktop returned. SSH was subsequently recovered over a temporary phone hotspot because the saved home Wi-Fi connection repeatedly failed during association.

## Confirmed after boot

Read-only inspection of the running Pi confirmed:

- A new kernel boot ID and short uptime; kernel remains `6.18.65+rpt-rpi-2712`.
- Persisted `piscreen,drm,speed=16000000,rotate=90` alongside `vc4-kms-v3d`.
- SPI-1 enabled at native 320×480 with transform 90 and **30 Hz custom timing**. The broken 0.007 Hz mode is listed but is not current.
- Dell HDMI-A-1 enabled at 1920×1200, landscape.
- ADS7846 mapping and the calibrated matrix retained in the user labwc configuration.
- labwc, kanshi, wf-panel-pi and Squeekboard running after login.
- HDMI main panel and SPI compact dock configuration retained.
- Supplied-logo wallpaper checksum matches the repository asset.
- Tritone video/image default application associations retained.

These checks establish persistence of the installed configuration. The operator subsequently confirmed touchscreen taps/window close, menu scrolling, onscreen keyboard typing and Event Mode checks passed on 4 December (“all good”). Separate post-boot media launching on each display remains to be recorded. Process presence alone is not proof of interactive behavior.

## Initial network failure and subsequent recovery

The home Wi-Fi profile has a saved secret, autoconnect enabled and automatic IPv4. Both home AP bands are visible. Australia is configured as the regulatory country. Initial logs showed repeated `CTRL-EVENT-ASSOC-REJECT` with `status_code=16` and a zero BSSID, followed by association timeouts. Those attempts did not reach a successful WPA key handshake. A `no-secrets` message at the end of retries does not by itself establish that the saved password was missing or incorrect.

The phone hotspot eventually reaches the WPA handshake and obtains DHCP successfully. No undervoltage flags were reported. These observations narrow the fault but do not prove its cause. Firmware downgrades or global security changes have not been applied.

A temporary cloned-profile test tried 5 GHz and 2.4 GHz separately with power saving disabled. Both attempts timed out with the same association failure. The Pi returned to the hotspot automatically and the temporary profile was deleted; the original home profile was unchanged. Disabling power saving is therefore not a verified fix and is not being baked into the image. On-device profile backups were retained. Passwords and connection-profile backups must remain on the device and are not repository artifacts.

At 07:18 on 4 December, direct SSH inspection confirmed the Pi connected to **Raigala**, using `10.0.0.19/24` with gateway `10.0.0.138`, on 5 GHz channel 36. NetworkManager recorded successful association, completion of the WPA four-way handshake at 07:16:34, and DHCP activation at 07:16:36. This confirms current connectivity, not a diagnosed permanent fix. No firmware downgrade or permanent Wi-Fi workaround was applied by this troubleshooting session. The cause of the earlier failure remains unknown; automatic home-network reconnection after a further reboot is still unverified.

## Remaining release checks

- Validate automatic home-network reconnection after a separately authorized reboot; investigate further if the association failure recurs.
- Record post-boot media launching on each display; touch, menu, keyboard and Event Mode interaction checks are operator-confirmed.
- Test HDMI unplug/replug and fallback behavior.
- Build a fresh image from the final revision and boot-test it separately when storage is available. The installed-Pi reboot does not validate a newly built image.

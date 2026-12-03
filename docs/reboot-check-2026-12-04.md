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

These checks establish persistence of the installed configuration. Physical touch accuracy, menu scrolling, keyboard typing and media launching should still be checked after this boot. Process presence alone is not proof of interactive behavior.

## Network issue still under investigation

The home Wi-Fi profile has a saved secret, autoconnect enabled and automatic IPv4. Both home AP bands are visible. Australia is configured as the regulatory country. Logs show repeated `CTRL-EVENT-ASSOC-REJECT` with `status_code=16` and a zero BSSID, followed by association timeouts. The connection does not reach a successful WPA key handshake. A `no-secrets` message at the end of retries does not by itself establish that the saved password was missing or incorrect.

The phone hotspot eventually reaches the WPA handshake and obtains DHCP successfully. No undervoltage flags were reported. These observations narrow the fault but do not prove its cause. Firmware downgrades or global security changes have not been applied.

A temporary cloned-profile test tried 5 GHz and 2.4 GHz separately with power saving disabled. Both attempts timed out with the same association failure. The Pi returned to the hotspot automatically and the temporary profile was deleted; the original home profile was unchanged. Disabling power saving is therefore not a verified fix and is not being baked into the image. On-device profile backups were retained. Passwords and connection-profile backups must remain on the device and are not repository artifacts.

## Remaining release checks

- Resolve the home-network reconnect failure and validate reconnection.
- Complete the post-boot physical interaction checks above.
- Test HDMI unplug/replug and fallback behavior.
- Build a fresh image from the final revision and boot-test it separately when storage is available. The installed-Pi reboot does not validate a newly built image.

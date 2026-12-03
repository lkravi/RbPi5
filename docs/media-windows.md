# Media windows follow the launch screen

Videos and images opened through their file associations start maximized in the usable area of the display under the mouse/stylus when the window appears. On SPI this is the upright 480×320 desktop minus the panel/title bar; on the Dell it is the 1920×1200 desktop minus those bars. Media keeps its aspect ratio. This is window maximization, not fullscreen, so close controls remain available.

- Video: `com.tritonelabs.Video.desktop` launches a separate VLC instance with embedded video and automatic resizing to the video's native dimensions disabled. Existing playback windows are not commandeered on another output. Audio associations are unchanged.
- Images: `com.tritonelabs.Image.desktop` uses `imv-x11` via XWayland with scale-to-fit. It replaces Chrome as the initial default for common image formats. The labwc decoration supplies a close button; `q` also closes imv, arrows change between supplied images, and `f` toggles fullscreen.
- Labwc rules start with a small geometry, place the window near the cursor, then maximize it. imv's own X11 geometry requests are ignored to prevent it reverting the fitted size. Its native Wayland backend was tested but selected the wrong output during asynchronous placement/maximization, so the tested XWayland backend is used.
- VLC rules match the main player title rather than indiscriminately maximizing error dialogs. Keep the cursor on the intended output until the window opens. If you move a maximized player to the other display, restore/move/maximize it there; opening a file from that screen creates a new appropriately placed window.

## Installation and persistence

The official image builder installs `imv`. `scripts/install-display` adds backed-up rules to the system labwc configuration and installs the two desktop entries plus `tritone-media-window-setup`. The standard labwc `-m` session merges the global and user configurations; do not replace the user touch calibration with a separate minimal config.

`tritone-media-window-setup` runs once at desktop login to set common video/image MIME associations. It records completion in `~/.config/tritone/media-window-defaults-v1`, preserving later user application choices. To explicitly restore the Tritone associations, run `tritone-media-window-setup --force` as the desktop user. Previous MIME configuration is backed up under `~/.config/tritone/backups/media-defaults-*`. Reinstalling files does not require a reboot; reload labwc settings after updating rules.

The sizing rules are independent of media paths: `Local/Videos`, `Local/Images`, event subdirectories and cloud media all behave the same. The existing media-copy and cloud-sync tools are unchanged.

## Verification and limits

Live tests on the Pi verified VLC's player controls and close button fit SPI, and imv displays an image fitted to SPI with a close button. HDMI tests verify large maximized image/video windows. Test video launches were muted and paused; these checks verify window placement, not codec performance or audio routing. Fresh-image boot/login still needs validation. Tests cover XML namespaces, preservation of touch/unrelated rules, idempotency and the intended application-specific rules.

Restoring MIME backups changes preferred viewers; restoring the relevant `.before-media-windows-*` labwc backup and reconfiguring the compositor restores earlier placement. Such backups include the entire XML at that point, so reconcile any subsequent calibration changes before restoring one.

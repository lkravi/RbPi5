# Tritone Labs Raspberry Pi 5

Build Raspberry Pi OS Desktop ARM64 for the Tritone AV workstation, using the **pinned official Trixie image**, not the vendor Bookworm image. The MHS3528 touchscreen works alongside the Dell HDMI monitor through DRM/KMS and labwc/Wayland. Media sync, X32 Edit, playback, presentation and measurement tools remain included.

## Latest verified build

**0.1.1-rc1**, including X32 Emergency Touch and persistent live zoom, built successfully from `c5de08a`. [Download the artifact](https://github.com/lkravi/RbPi5/actions/runs/47227259979) while retained by GitHub. The downloaded Mac copy is in `dist/verified-47227259979/release-0.1.1-rc1/`; all five checksums passed. Older generated images were removed at the operator’s request. Original vendor and recovery-card images were preserved. Fresh-image boot testing remains pending.

## Build the current official image

- **GitHub:** run **Build official Pi 5 image** under Actions. It downloads and verifies the official base automatically; no vendor image or `BASE_IMAGE_URL` secret is needed. Download `tritone-pi5-official` and extract the artifact ZIP.
- **Apple Silicon Mac:** install Lima, then run `scripts/build-mac`. It uses an ARM64 Ubuntu VM and copies the finished image and checksum to `dist/`.
- **ARM64 Ubuntu:** with sudo, util-linux, udev, coreutils, xz-utils, e2fsprogs, parted, cloud-guest-utils, curl and systemd-container installed, run `scripts/build-official`.

Running `scripts/build` without arguments also selects the official build. The vendor path requires an explicit vendor-image argument or `TRITONE_PROFILE=vendor`.

Allow about 25 GB of free space beyond the base image. The output is `dist/tritone-pi5-official.img.xz` with a SHA-256 checksum. The official base URL and hash are pinned in `scripts/build-official`. Package repositories, Chrome and X32 downloads are additional live build inputs; keep the checksum of each tested finished image.

The builder modifies a copy of the base. It installs the AV software, mounts **both root and boot partitions**, persists the DRM overlay and touch matrix, installs live display shortcuts and enables user-session setup through desktop autostart. There is no flashing step in the builder.

The installed Pi has now been rebooted: display configuration, branding and media defaults persisted. Home Wi-Fi subsequently reconnected successfully; automatic reconnection after another reboot remains unverified. See the [4 December reboot check](docs/reboot-check-2026-12-04.md) for confirmed results and remaining validation.

## Will the fixes survive reinstalling?

**Yes, when reinstalling a newly built official image from this revision or later.** Boot configuration, calibration, output profiles, panel handling, branding and launchers are now generated from tracked repository files. They are not dependent on a one-off SSH command or a file in `/tmp`.

An old image already in `dist/`, an old Actions artifact, or an unmodified Raspberry Pi OS image does not acquire these changes automatically. Build a fresh image and check its checksum before using it. On first desktop login, the image creates the user's profiles and executable shortcuts; the default is touchscreen mode. Selecting another mode saves that user's preference.

Reflashing still erases the card's local media, rclone credentials, network/account settings and later user customizations. Back those up separately. The repo reproduces the software configuration, not personal data or secrets. No storage has been flashed during this repair; this Pi has no spare card, so schedule any reinstall deliberately.

## Update an existing official-image Pi

Copy or clone this checkout onto the Pi, then run:

```sh
sudo scripts/build-touch-menu
sudo scripts/install-display /
tritone-desktop
tritone-display both
```

Run the last two commands as the logged-in desktop user from a desktop terminal. The display installer requires Python 3, python3-gi, gir1.2-gtk-3.0, wfplug-imenu, Squeekboard, imv, wlr-randr and kanshi; the image builder supplies them. Diagnostic tools are libinput-tools, evtest, grim and wlrctl. The installer backs up edited files and never reboots or restarts the session. If the overlay was not already loaded at runtime, it needs an approved reboot before the screen exists.

Existing user labwc settings can override the installed global matrix. Reconcile previous user calibration as described in the [touchscreen engineering guide](docs/touchscreen.md); do not stack matrices.

## Media sizing

Video and image file launches open fitted to the screen under the mouse or stylus: compact on SPI and large on HDMI, with the close button accessible. See [media window behavior and setup](docs/media-windows.md). Existing media-sync and audio tools remain unchanged.

## Desktop branding

Fresh builds include a black wallpaper with the centered Tritone Labs logo. The editable artwork, installation, replacement and rollback instructions are in the [branding guide](docs/branding.md). Existing user wallpaper choices are preserved unless branding is explicitly applied with `tritone-branding --user`. The original logo is tracked at `images/tritone-labs-alfa.png`, with a reproducible renderer and pre-rendered assets.

## Display shortcuts

All modes retain both connected outputs. The Dell stays at 1920×1200; the small screen stays upright at an effective 480×320.

| Shortcut | Left display | Top bar |
| --- | --- | --- |
| 3.5-inch Touchscreen | SPI-1 | Full bar on HDMI; compact top bar on SPI |
| HDMI Monitor | HDMI-A-1 | Full bar on HDMI; compact top bar on SPI |
| Both Displays | HDMI-A-1 | Full bar on HDMI; compact top bar on SPI |

Switches apply live and remember the mode. With both displays connected, HDMI Monitor and Both Displays share the same layout. Wi-Fi and Bluetooth remain on the full HDMI bar. The SPI bar uses wf-panel-pi's built-in dock at the top, with menu, launchers, volume and clock; it avoids long task labels. This is one panel process, not two competing instances. Touch-friendly window controls remain enlarged while SPI is enabled.

Kanshi also has touchscreen-only and HDMI-only profiles. With only SPI connected, its single compact bar includes Wi-Fi/Bluetooth status; the second bar is hidden. Failed changes attempt to retain a usable display. Both bars use the top layer and an ordered monitor/widget refresh for wf-panel-pi 1.43. Large browser, office and mixer dialogs still need HDMI.

## Documentation and validation

- [52Pi KZ-0060 vendor hardware reference](https://wiki.52pi.com/index.php?title=KZ-0060): kit specifications, assembly and vendor-image reference; see the touchscreen guide for this project’s official-Trixie setup.
- [Touchscreen engineering guide](docs/touchscreen.md): official-image driver setup, calibration evidence and math, compositor behavior, panel and launcher issues, rebuild file map, diagnostics and recovery.
- [Operator guide](docs/guide.txt): display controls, media workflow, X32, JACK, cloud sync and everyday commands.
- `python3 -m unittest discover -s tests`: configuration, calibration, panel and rollback checks.

On 3 December 2026, live testing on kernel 6.18.65+rpt-rpi-2712, labwc 0.20.2 and wf-panel-pi 1.43 verified both outputs through all three modes, simultaneous bars on HDMI and SPI, five calibrated application clicks, and a stylus button activation and window-close action. A Bluetooth-mouse test button and desktop Event Media launch also succeeded after cancelling old modal dialogs. The installed driver configuration and matrix are persisted. See the engineering guide for the measured accuracy and remaining tests.

**Still awaiting verification:** greeter behavior, post-reboot physical interaction, HDMI cable removal/reconnection, automatic home Wi-Fi reconnection and a freshly built image. Installed overlay loading was confirmed after reboot. No storage has been flashed. Automated checks do not replace these tests.

## Legacy vendor build (not the current deployment)

Vendor OS reference: [52Pi MEGA image folder](https://mega.nz/folder/6uR0SYLS#t4DJRQLX6F-Uv-i7jCaCKQ), linked from the KZ-0060 wiki. Its current contents are not verified; use the separately verified original-card backup for known recovery provenance.

The old Bookworm path remains for recovery/reference. Put the vendor image named in `config/base.sha256` at the repository root and run `scripts/build "/path/to/vendor.img"` on ARM64 Linux. This produces `dist/tritone-pi5.img.xz` and uses the legacy `scripts/display` KMS-toggle/reboot behavior. Do not run that switcher on official Trixie. Git ignores base images, generated images and credentials. The GitHub workflow and Mac builder now use the official path instead.

## Event operations and releases

See the [five-stage project plan](docs/project-plan.md) and [operations and recovery guide](docs/operations.md). New images include Event Mode, Health Check and private settings backup tools. Existing installations can add them with `sudo scripts/install-operations /`, followed by `tritone-desktop` as the desktop user.

`VERSION` names the release candidate. Builds also produce `dist/release-VERSION/` with a versioned image, SHA256SUMS, source revision, installed package manifest, pinned base reference and release notes. Verify with `sha256sum -c SHA256SUMS` (Mac: `shasum -a 256 -c SHA256SUMS`). Package/download inputs remain live; this is a traceable build, not a bit-for-bit reproducibility guarantee.

## X32 on the touchscreen

[X32 Emergency Touch](docs/x32-touch.md) provides a normal-sized virtual X32 desktop with arrow navigation and scrollbars on the small screen. It uses separate preferences and leaves the normal HDMI editor unchanged. This feature was added after the 0.1.0-rc1 image; a new build is required to include it in an image.

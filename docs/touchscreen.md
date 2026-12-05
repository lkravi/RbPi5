# MHS3528 touchscreen on official Raspberry Pi OS

This records the live repair made on 3 December 2026 and the configuration now reproduced by the official-image builder. The starting OS is official Raspberry Pi OS Desktop ARM64, Debian Trixie. The original vendor Bookworm image is a recovery reference, not a build dependency for the current deployment.

## Hardware and tested software

| Item | Observed configuration |
| --- | --- |
| Computer | Raspberry Pi 5 |
| Kernel | 6.18.65+rpt-rpi-2712 |
| Desktop | labwc 0.20.2, wlroots 0.20.2, Wayland |
| Panel | wf-panel-pi 1.43 |
| Small display | MHS3528, 3.5-inch SPI, ILI9486 controller |
| Touch | ADS7846 resistive input, device name `ADS7846 Touchscreen` |
| HDMI | Dell P2423 on HDMI0, connector `HDMI-A-1`, 1920×1200 |
| SPI output | `SPI-1`, native 320×480, Wayland transform 90, scale 1 |

DRM card and input event numbers can change. During diagnosis SPI registered as card2 and touch as event9; these numbers are **not** used by the installed mapping. The SPI mode's reported refresh was 0.007 Hz; preserve its native mode rather than inventing a custom refresh rate.

## Vendor hardware reference

[52Pi KZ-0060 kit documentation](https://wiki.52pi.com/index.php?title=KZ-0060) describes the Raspberry Pi 5 case kit with a 3.5-inch 480×320 resistive touchscreen and active-cooler compatibility. It includes assembly illustrations and a link to the vendor-provided OS image. Added for future reference on 5 December 2026.

Direct vendor OS download folder: [52Pi vendor images on MEGA](https://mega.nz/folder/6uR0SYLS#t4DJRQLX6F-Uv-i7jCaCKQ). This link is published on the KZ-0060 wiki and was supplied by the operator; folder contents and downloaded-image checksums have not been independently verified. It is not an input to the current official-image builder.

The vendor page recommends its precompiled image. This project instead uses official Raspberry Pi OS Trixie with the DRM overlay, orientation, touch calibration and desktop fixes documented below. Treat the vendor OS/flashing instructions as historical recovery context; they do not replace this project's current build procedure or establish Trixie driver compatibility.

## Why the vendor switch script was unsuitable

The old `scripts/display` toggles `dtoverlay=vc4-kms-v3d` and reboots. The first official-image build deliberately omitted its display shortcuts to avoid applying that vendor-specific arrangement on Trixie. Consequently the official desktop initially lacked both the SPI setup and usable replacement shortcuts.

The working official-image arrangement keeps vc4 KMS enabled and adds the SPI DRM driver alongside it. It does not replace the display backend, disable HDMI or depend on X11 `xrandr`/`xinput` configuration.

The successful runtime diagnostic was:

```sh
sudo dtoverlay piscreen drm speed=16000000 rotate=90
```

It registered `ili9486drmfb`, `SPI-1` and `ADS7846 Touchscreen`, while HDMI remained connected. Runtime overlay loading alone does **not** survive reboot. The persisted boot configuration now contains:

```ini
dtoverlay=vc4-kms-v3d

[all]
dtoverlay=piscreen,drm,speed=16000000,rotate=90
```

`configure-touch` preserves the existing KMS line and other boot settings, backs up both edited configs, and refuses conflicting existing piscreen settings. The `[all]` scope matters: do not accidentally append the SPI overlay inside an unrelated board-specific section.

The image builder must mount partition 1 at the mounted root's `boot/firmware` before editing `config.txt`. Writing into that directory while only partition 2 is mounted would put the setting in the wrong filesystem. Cleanup now unmounts boot before root.

## Picture orientation and touch are separate

The observed upright picture uses **Wayland transform 90**, producing a 480×320 logical desktop from the 320×480 native output. Preserve this transform. The driver's `rotate=90` parameter is also part of the tested arrangement; matching numeric rotation values at different layers does not mean either one can be removed.

Mapping ADS7846 to `SPI-1` fixes the destination display, but does not by itself correct the resistive coordinates. The user config initially already had output mapping and mouse emulation, with no calibration matrix. The udev device properties contained no `LIBINPUT_CALIBRATION_MATRIX` override.

Installed labwc configuration, inside its existing root element:

```xml
<touch deviceName="ADS7846 Touchscreen" mapToOutput="SPI-1" mouseEmulation="yes" />
<libinput>
  <device category="ADS7846 Touchscreen">
    <calibrationMatrix>0.02821282 1.12812702 -0.09500373 1.11785530 -0.00875827 -0.06416061</calibrationMatrix>
  </device>
</libinput>
```

The tracked source of the matrix is `config/touch-matrix.txt`. `scripts/configure-touch` installs it into `/etc/xdg/labwc/rc.xml` while retaining unrelated configuration. The Pi desktop runs labwc with `-m` (merged configuration). Existing `~/.config/labwc/rc.xml` settings have precedence; the live user's matching calibrated block was updated and backed up during repair. A restored old home directory can therefore reintroduce an obsolete matrix even when the new image's global settings are correct. Check both locations. Custom sessions that do not merge the global configuration need the block in their effective config.

`libinput list-devices` opens its own libinput context. Its reported identity/default calibration does not establish the matrix active inside labwc. Verify the configuration actually loaded by the compositor and measure coordinates received by an application.

## Calibration evidence and transform composition

Early approximate inset taps gave top-left `(3692,867)`, top-right `(430,747)` and bottom-left `(3755,3528)`. They established that raw X decreases to the right and raw Y increases downward. They were not exact calibration targets.

Five subsequent displayed targets were measured with a stylus. Raw axes reported a range of 0–4095. The following raw values are medians of the samples in each press:

| Target, logical pixels | Raw X | Raw Y | Samples |
| --- | ---: | ---: | ---: |
| (24, 24) | 3708 | 505 | 13 |
| (455, 24) | 442.5 | 601 | 14 |
| (455, 295) | 443.5 | 3659.5 | 12 |
| (24, 295) | 3755 | 3591 | 9 |
| (240, 160) | 2082 | 2159 | 13 |

Let `r = (rawX/4095, rawY/4095, 1)`. Least-squares fitting to target coordinates normalized by `(480,320)` gave the desired physical-screen mapping:

```text
A = [ -1.11785530   0.00875827   1.06416061 ]
    [  0.02821282   1.12812702  -0.09500373 ]
    [  0            0            1          ]
```

Applying A directly as the libinput matrix was wrong on this running compositor: the output transform acted on those coordinates too. A diagnostic tap with raw `(3733,548)` reached approximately `(440.86,14.84)` instead of the top-left target. This established the effective additional transform `T(u,v)=(1-v,u)` for the active output arrangement.

The installed libinput matrix is therefore `C = inverse(T) × A`:

```text
C = [ 0.02821282   1.12812702  -0.09500373 ]
    [ 1.11785530  -0.00875827  -0.06416061 ]
    [ 0            0           1          ]
```

This was established by raw-input and application-coordinate measurements, not by assuming a generic rotation matrix. Recheck the composition after changing the output transform, driver options or compositor. Do not add another udev or X11 matrix on top of it.

An independent five-tap verification received:

| Target | Application coordinate | Error, pixels |
| --- | --- | --- |
| (24, 24) | (18.05, 32.42) | (-5.95, +8.42) |
| (455, 24) | (454.69, 18.52) | (-0.31, -5.48) |
| (455, 295) | (462.30, 290.39) | (+7.30, -4.61) |
| (24, 295) | (24.73, 296.25) | (+0.73, +1.25) |
| (240, 160) | (238.24, 164.77) | (-1.76, +4.77) |

Observed Euclidean error was about 1.4–10.3 pixels. A separate window fitting on the small screen subsequently received both a stylus button activation and its title-bar close action. This is a measured starting calibration for this panel, not a promise of pixel-perfect accuracy or identical calibration on another unit. The touchscreen modes use larger 36-pixel title-bar button targets. For finer calibration, collect repeated precise targets and validate independent taps, including close buttons near edges.

## Live switching and recovery behavior

`scripts/display-wayland` becomes `/usr/local/bin/tritone-display` on the official image. The legacy `scripts/display` remains only for the vendor build.

- `touch`: SPI at `(0,0)`, Dell at `(480,0)`.
- `hdmi`: Dell at `(0,0)`, SPI at `(1920,0)`.
- `both`: same layout as hdmi.

All three now show the full main bar on HDMI and a compact top bar on SPI when both are connected. The compact bar is the built-in `[dock]` surface of the same wf-panel-pi process, configured with `position=top`, `layer=top`, `exclusive=true`, `offset=0`, `autohide=false` and 32-pixel icons. It has a menu, launchers, volume and clock; the main HDMI bar retains the full status area including Wi-Fi and Bluetooth. Do not start a second wf-panel-pi instance: it is a singleton application.

When only one display is enabled, the main bar moves there and the dock has empty widget lists so it is hidden. SPI-only mode includes Bluetooth and network widgets and omits expanding task labels to fit 480 pixels. The larger title-bar buttons remain enabled whenever SPI is active, including HDMI mode.
- `start`: restores the saved mode at desktop login, defaulting to touch for a new user.

All three retain both connected outputs. Kanshi profiles also handle SPI-only and HDMI-only connections. Profiles identify connectors by name, not card number. The helper dry-runs output changes, verifies the resulting modes/positions, serializes switches, saves prior configuration, and attempts SPI recovery if applying a change fails. It never toggles KMS or requests a reboot.

The panel needed additional handling. Moving its monitor and replacing its widgets together could leave the bar invisible. The final helper keeps it on the **top layer**, applies theme changes before panel changes, and separates moving an empty bar from populating it. Visible bars on both screens were verified after this correction. The desktop session remained running, but panel logs subsequently revealed automatic panel respawns during widget replacement. Avoid replacing widgets while a menu is open; explicitly obtain approval before a deliberate panel restart. Original panel and theme settings are saved as a baseline. The full HDMI bar preserves the original widget layout; the original theme is restored when SPI is absent. The earlier single-bar implementation moved the main bar between screens; it was superseded by the dual-bar arrangement after the user requested full status visibility on HDMI while retaining touch controls.

Kanshi runs post-profile commands to put the panel on the available output, including a disconnected-HDMI fallback. The settings UI can rewrite the kanshi config; the next Tritone shortcut or login restores the saved Tritone mode. Physical cable removal/reconnection still needs a hardware test.

## Why the desktop seemed stuck

Two separate problems obscured the working touch mapping:

1. An orphaned root-owned `sudo evtest --grab` wrapper remained after the original raw test and consumed substantial CPU. It was identified by PID, command line and parent before termination. Do not broadly kill input or compositor processes. Tests must release grabs and close input file descriptors on completion; use bounded capture times.
2. Desktop launchers produced repeated **Execute File** dialogs, some wider than 480 pixels, with close controls outside the visible screen. The initial change to executable, user-owned copies did not eliminate these prompts; this remains under investigation. Existing dialogs can be cancelled with Escape after focusing the specific dialog.

A later mouse report had the same modal-dialog complication: the pointer moved on HDMI, but desktop-icon actions appeared blocked while two Execute File dialogs and a Rename File dialog remained open. No keys/buttons were stuck in the kernel input state. A separate fullscreen GTK test button on HDMI received a physical Bluetooth-mouse click; after the old dialogs were cancelled, Event Media opened normally from the desktop. `wlrctl toplevel list` identified those windows without restarting the desktop.

Do not treat every missed close action as calibration failure. First check that the actual control is visible and that a modal dialog is not consuming input. Full X32, browser and office interfaces often exceed 480×320 and should use HDMI.

## Rebuild and reinstall file map

| Tracked source | Installed effect |
| --- | --- |
| `scripts/build-official` | Downloads and verifies the pinned official base |
| `scripts/build-mac` | Runs the official builder in an ARM64 Lima VM |
| `.github/workflows/image.yml` | Builds the official image in Actions, without a vendor-image secret |
| `scripts/build` official profile | Default with no arguments; installs dependencies, mounts boot and invokes the display installer |
| `scripts/configure-touch` + `config/touch-matrix.txt` | Boot DRM overlay and global labwc touch mapping/calibration |
| `scripts/install-display` | Installs live helper, autostart, three shortcuts and guide; retires legacy X11 autostart |
| `scripts/display-wayland` | Creates/restores per-user kanshi, panel and theme configuration |
| `config/display-autostart.desktop` | Restores the user's display mode each desktop login |
| `scripts/desktop` + `config/tritone-*.desktop` | Creates executable desktop launchers; preserves AV/media launchers |
| `tests/test_display.py` | Checks idempotency, conflicts, matrix composition, rollback and panel handling |

A fresh **official image built from this revision** contains these changes. First login creates the new user's files; it does not depend on the repaired user's old home directory. Existing image files and previously downloaded artifacts must be rebuilt to receive changes. An unmodified official OS can instead be updated with `sudo scripts/install-display /`, followed by the user commands in the README.

The image does not include event media, rclone secrets, account passwords or later user customizations. Back those up separately before a planned reinstall. Do not flash the only working card merely to test documentation changes. The verified original-card backup, `~/Pi-Backups/Tritone-Pi5-20261203-184532.img` on the Mac, remains a separate recovery asset; it is not committed to Git or modified by these scripts.

## Diagnostics without disrupting the desktop

From a desktop terminal, `wlr-randr` and `labwc --reconfigure` inherit the correct environment. Over SSH, identify the active socket and compositor first:

```sh
loginctl list-sessions
pgrep -a -u "$(id -u)" -x labwc
ls /run/user/"$(id -u)"/wayland-*
export XDG_RUNTIME_DIR=/run/user/"$(id -u)"
export WAYLAND_DISPLAY=wayland-0  # use the socket actually found above
wlr-randr
cat /proc/bus/input/devices
libinput list-devices
wlrctl toplevel list
```

Read `~/.config/labwc/rc.xml`, `/etc/xdg/labwc/rc.xml`, `~/.config/kanshi/config`, `~/.config/wf-panel-pi/wf-panel-pi.ini` and udev properties for the discovered ADS7846 event device. For a compositor reload from SSH, set `LABWC_PID` to the verified labwc PID and run `labwc --reconfigure`. This reloads settings; do not start another compositor or restart lightdm.

For a bounded raw capture, use `timeout 30s evtest /dev/input/<discovered-event>`. The desktop user is in the input group on this Pi. Use `--grab` only during a deliberate isolated calibration, because it prevents normal desktop touch delivery. Check the exact remaining process and file descriptors if a test does not exit.

The original Mac-to-Pi SSH failure was not reproduced in this session: the LAN was reachable but password authentication was needed. A temporary SSH multiplex connection authenticated locally allowed diagnostics without exposing a password or bypassing host verification. Do not disable host-key checking to work around reflash-related key changes.

## Backups and rollback

- Boot config and global labwc config: timestamped `.before-tritone-*` siblings.
- Installed system files: `/var/backups/tritone-display/<timestamp>/`.
- User configs and old desktop launchers: `~/.config/tritone/backups/`.
- Original panel/theme baseline: `~/.config/tritone/panel-original.ini` and `theme-original.txt`.
- Selected display mode: `~/.config/tritone/display-mode`.

Restore only the relevant files from the chosen backup. Reload labwc after restoring its user configuration and send SIGHUP to the verified user kanshi PID after restoring its profiles. Restoring boot-overlay configuration affects a subsequent boot. Always obtain approval before rebooting, restarting the desktop, or flashing storage. Keep HDMI connected during touch work.

## What has and has not been verified

Hardware-tested live: runtime SPI DRM registration alongside HDMI; upright transform 90; calibrated application coordinates; stylus button and window-close actions; all three output layouts; simultaneous full HDMI and compact SPI top bars; Bluetooth-mouse button activation and desktop Event Media launching after old modal dialogs were cleared; matching installed/repository helpers; removal of the stale test process. Boot settings and mapping were read back after installation.

Automated: idempotent boot/global-config updates including the real labwc XML namespace, refusal of conflicting overlays or disabled KMS, matrix/output-transform composition, both-output retention, single-output positioning, failed-apply recovery, panel refresh preserving the original full layout, simultaneous panel/dock assignment, single-output bar fallback with network controls, default official-build dispatch, and configuration creation for an empty user home. The empty-home test simulates output responses; it does not constitute a boot test.

Still awaiting hardware verification: reboot-time driver loading, login/greeter behavior, physical HDMI unplug/replug, and an image built from this final revision. No reboot, reflash or final image build was performed during the live repair. Recheck these before relying on a rebuilt card at an event.

Reference behavior: [labwc configuration](https://labwc.github.io/labwc-config.5.html), [labwc theme overrides](https://labwc.github.io/labwc-theme.5.html), and the [Raspberry Pi panel implementation](https://github.com/raspberrypi-ui/wf-panel-pi). The calibration numbers and verification results above come from this hardware, rather than those general references.

### Small-screen application menu

The stock cascading `smenu` clips on a 480×320 output. The SPI bar uses Raspberry Pi’s `wfplug-imenu` (`nmenu`) category/search menu instead; HDMI retains `smenu`. `scripts/configure-menu` backs up and adapts `/usr/share/wf-panel-pi/ui/gmenu.ui`: compact margins, Search above the content, a flexible scrolling area with a shared GtkAdjustment and a 32-pixel vertical scrollbar.

Upstream nmenu 0.15 dismisses its fullscreen window on any bubbled button release, including a scrollbar release. `patches/wfplug-imenu-scrollbar.patch` excludes GtkRange and text-entry interactions from that click-away handler, respects other reserved surfaces, and initially focuses the icon view so opening the menu does not immediately summon the keyboard. `scripts/build-touch-menu` builds upstream commit `551255856035fa43f1c6d1b92ddd07973bf18437` with this patch and atomically replaces the plugin after backing up the original. It does not restart the running panel. The official image build invokes it inside the ARM root filesystem. A package update can replace both the plugin and UI; reapply the build helper and configure-menu after such an update.

Current validation: after the user authorized a panel-only restart, the patched menu was loaded and remote pointer clicks scrolled to Help/Preferences without dismissing it. Clicking Search displayed Squeekboard on SPI while leaving Search visible. The initial restart alone did not resolve freezing; after the 30 Hz timing correction below and restarting the panel/keyboard, the user confirmed scrolling and on-screen keyboard typing both work. Fresh image and reboot validation remain outstanding.

Squeekboard was installed but not running after the original runtime overlay activation. Starting `/usr/bin/sbout` enabled the keyboard in the live session. The standard `squeekboard.desktop` autostart invokes `sbtest`, which starts it when libinput detects a touchscreen. Persisting the overlay makes that device available at normal login; this still needs a reboot/login test. `config/squeekboard-output`, installed as `/usr/share/squeekboard/output`, sets `SQUEEKBOARD_PREFERRED_OUTPUT=SPI-1`. The compact bar configuration includes the `squeek` manual toggle for applications that do not request a keyboard automatically. Automatic appearance depends on application text-input support; it is not guaranteed for every app. See [Raspberry Pi’s touchscreen support description](https://www.raspberrypi.com/news/a-new-release-of-raspberry-pi-os/).

### Critical ILI9486 refresh timing correction

The running 6.18.65 driver advertised native SPI mode 320×480 at **0.007 Hz**. That caused menu and keyboard redraws to stall: pointer events could be accepted while the displayed content appeared unresponsive. The menu dismissal patch alone did not fix this separate problem. An [upstream ILI9486 report and proposed driver fix](https://lore.gitlab.freedesktop.org/drm-ai-reviews/20260223171247.503277-1-mail%40singulared.space/) describes the near-zero refresh metadata from DRM_SIMPLE_MODE and its effect on toolkit redraw scheduling.

Live workaround, tested on this Pi without replacing the kernel:

```sh
wlr-randr --dryrun --output SPI-1 --custom-mode 320x480@30Hz
wlr-randr --output SPI-1 --custom-mode 320x480@30Hz
```

Keep transform 90 and the calibrated touch matrix. This is scheduling metadata, not a claim of 30 full-screen frames per second over the 16 MHz SPI bus. The output readback must report the current mode at 30 Hz, even if the broken native mode remains listed as preferred. Already-running GTK clients can retain stale timing; restarting just wf-panel-pi and Squeekboard after the mode change restored immediate menu scrolling and keyboard text updates. The user subsequently confirmed both work with the stylus. No compositor restart or reboot was performed.

`scripts/display-wayland` now uses `--custom-mode 320x480@30Hz` for switching and recovery, and writes `mode --custom 320x480@30Hz` into both kanshi SPI profiles. Verification rejects the near-zero native rate; the regression test covers that distinction. The image builder installs this helper, so future generated configurations retain the workaround. Fresh-image boot/login testing is still pending.

## Post-reboot update

The installed Pi has now booted with the persisted overlay, transform, calibrated mapping and custom 30 Hz mode. See the [4 December reboot check](reboot-check-2026-12-04.md) for the exact evidence, the separate Wi-Fi reconnection issue, and interaction/image-build checks still pending. Earlier “no reboot” statements describe the original live repair, not this later validation.

# Tritone desktop branding

The default wallpaper is solid black with the supplied **Tritone Labs — Audio | Video | Production** logo centered on each display. The original `images/tritone-labs-alfa.png` is preserved unchanged.

## Tracked files

| File | Purpose |
| --- | --- |
| `images/tritone-labs-alfa.png` | User-supplied original logo |
| `scripts/render-branding` | Reproducible SVG composition and PNG rendering from that logo |
| `assets/branding/wallpaper.svg` | Self-contained 2400×1600 composition embedding the original logo |
| `assets/branding/wallpaper.png` | Pre-rendered wallpaper installed on the Pi; no renderer required during an image build |
| `scripts/install-branding` | Installs artwork and configuration helper into a mounted image or live root |
| `scripts/configure-branding` | Sets wallpaper keys and backs up changed PCManFM configuration files |
| `scripts/build` | Installs branding for both official and explicit legacy vendor builds |

The installed artwork lives in `/usr/local/share/tritone/branding/`. PCManFM uses `wallpaper_mode=fit` with a black background, preserving the artwork's proportions on both the 1920×1200 Dell and the 480×320 touchscreen. The wordmark is centered on each display, not across their combined desktop. Desktop icons can overlap the wallpaper on the small screen; branding does not rearrange them.

## Fresh images and existing users

The builder updates `/etc/xdg/pcmanfm/default/desktop-items-0.conf` and `desktop-items-1.conf`, plus any other existing desktop-items defaults. New users inherit these settings. It does not change media, X32, AV launchers, touch mapping, display timing, or panel configuration.

The installer deliberately preserves existing per-user wallpaper choices. To apply the branding to an existing desktop, run from the repository on the Pi:

```sh
sudo scripts/install-branding /
tritone-branding --user
pcmanfm --reconfigure
```

The last two commands run as the logged-in desktop user, not root. From SSH, use that user's live `XDG_RUNTIME_DIR`, `WAYLAND_DISPLAY` and session D-Bus address. `--reconfigure` reloads wallpaper settings without terminating the desktop or applications. No autostart job continually resets the wallpaper: later user choices remain respected.

## Replacing the artwork

Replace the source logo in `images/tritone-labs-alfa.png`, then run the renderer with librsvg installed (for example, Homebrew `librsvg` on the Mac or `librsvg2-bin` on Debian). The current source is 2000×2000 with generous transparent margins; if replacing it with differently sized artwork, adjust the layout coordinates in the renderer:

```sh
scripts/render-branding
```

Check the result at both desktop sizes. The SVG embeds the original PNG without redrawing or retyping the logo. Commit the source, renderer and both generated assets, then reinstall branding or build a fresh image. Existing images in `dist/` and older downloaded artifacts do not update automatically.

## Backups and recovery

Changed configuration files receive sibling `.before-tritone-branding-TIMESTAMP` backups. Replaced artwork is saved under `/var/backups/tritone-branding/TIMESTAMP-PID/`. Restore the desired configuration backup to its original filename and run `pcmanfm --reconfigure`, or select another wallpaper in Desktop Preferences. Do not restore unrelated display or input configuration for a wallpaper change.

## Verification

The initial black wallpaper and temporary text wordmark were checked live using screenshots of both outputs, with desktop icons and top bars retained. The supplied-logo replacement has been rendered and inspected locally; live replacement verification is pending SSH reconnection. No reboot or desktop restart was performed. The builder integration and configuration idempotency were checked locally; a new image build, new-user login and reboot remain untested.

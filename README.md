# Tritone Labs Raspberry Pi 5
Build a flashable Raspberry Pi OS Bookworm ARM64 image for the MHS3528 3.5-inch SPI display and an HDMI0 monitor. The starting point is the original vendor image used at Tritone Labs. The filename and local SHA-256 fingerprint are in config/base.sha256. Keep the extracted .img separately.

## Local base image
The Mac path is recorded relative to your home directory in config/base-image.home-relative. To print it on your Mac, run `printf '%s/%s\n' "$HOME" "$(cat config/base-image.home-relative)"`. On Linux, scripts/build uses the same home-relative location by default or accepts an explicit image path. Hosted Actions runners still need BASE_IMAGE_URL.

## Build
On an Ubuntu Linux machine with sudo, util-linux, udev, coreutils and xz-utils, run scripts/build "/path/to/vendor.img" from this checkout. Allow about 20 GB of free space beyond the base image. The builder checks the fingerprint, modifies a copy of partition 2, and writes dist/tritone-pi5.img.xz and its checksum.

For GitHub Actions, set the repository Actions secret BASE_IMAGE_URL to an HTTPS direct download of the extracted .img, then run Build Pi 5 image from Actions. A MEGA folder page or archive will not match the pinned image. Download the artifact and extract the outer ZIP.

## Operate and update
Flash the resulting .img.xz to a spare microSD using Raspberry Pi Imager's custom image option. Boot the spare offline and change the vendor pi password locally before connecting it to your network. Configure Wi-Fi and verify the small screen, HDMI and USB audio before replacing the event card.

Use the Settings menu entries to switch displays. Save work before confirming the reboot. HDMI mode requests 1920x1200 landscape on HDMI-1 if connected. The touchscreen mode uses the vendor SPI configuration. To recover, copy config.txt.before-tritone back to config.txt on the boot partition after the first switch.

Edit scripts or config, update scripts/build to install new files or settings into the mounted image, commit, and run another build. This is a vendor baseline plus tracked changes. Wi-Fi credentials, subsequent live Pi changes, playlist media, Chrome and moOde are outside this initial image definition.

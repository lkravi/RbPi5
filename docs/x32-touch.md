# X32 Emergency Touch

Use **X32 Emergency Touch** from the desktop or **X32 Touch** in Event Mode. The regular **X32 Edit** shortcut remains unchanged for HDMI.

The touchscreen shows a scrollable portion of a 1280×800 virtual X desktop at normal pixel size. Use the persistent arrow bar or the thick horizontal/vertical scrollbars to reach controls. Home returns to the upper-left view. Dragging inside X32 can change a fader; pan using the outside navigation controls instead. This is an emergency access aid, not a redesign of the mixer interface.

X32 runs in a private 1280×800 Xvfb desktop. GTK-VNC displays it through an inherited Unix socket pair to x11vnc (`-inetd -rfbport 0`); no TCP remote-desktop port is opened. Xvfb also disables TCP access and uses a private Xauthority cookie. The display number is allocated dynamically. Openbox manages dialogs inside the virtual desktop. Normal outputs, touch calibration and audio routing remain unchanged.

## Live zoom buttons

Use **−** and **+** in the toolbar to change viewer zoom by 10 percentage points, from 40% to 150%. The percentage is the viewer scale relative to the virtual desktop; X32's own UI scale is separate. The toolbar stays full-sized, and GTK-VNC translates pointer coordinates for the scaled view. Zooming does not restart X32 or send mixer commands. Scrollbars and arrow buttons reach areas outside the viewport.

Viewer zoom is saved atomically in `~/.config/tritone/x32-zoom.json` and included in the general settings backup. New emergency editor profiles separately seed X32's native UI scale at 70%, an 820×500 editor window and complete channel banks. Existing emergency preferences are preserved.

## Separate settings and connection

Emergency X32 uses `~/.local/share/tritone/x32-emergency-home/` as its home/config directory. It starts with separate preferences and does not copy the regular editor's remembered mixer connection, scenes or settings. Later emergency-session settings may be remembered there. Normal X32 remains independent. Only one emergency instance is allowed per user.

Connect deliberately in Setup when needed. For operating an existing live mix, choose **Mixer → PC** when synchronizing so the editor receives the console's current state; **PC → Mixer** can overwrite the live mix. Navigation tests were performed disconnected and do not verify control of a real console. Save emergency editor scenes to a deliberate location and back them up separately. The general settings-backup tool does not include this isolated home.

The outer close button asks for confirmation, then closes only the emergency editor, nested window manager and nested display. Unsaved editor changes may be lost. Closing the X32 application itself closes the wrapper. Normal X32 and the desktop remain running.

## Installation and recovery

Official image builds install `xvfb`, `x11vnc`, `gir1.2-gtk-vnc-2.0`, `xauth`, `openbox` and GTK3/Python GI, then run `scripts/install-x32-touch`. To update an existing Pi:

```sh
sudo apt-get install --no-install-recommends xvfb x11vnc gir1.2-gtk-vnc-2.0 xauth openbox python3-gi gir1.2-gtk-3.0
sudo scripts/install-x32-touch /
tritone-desktop
```

Run the launcher as the desktop user. Installer backups live under `/var/backups/tritone-x32-touch/TIMESTAMP`; `previous/` contains replaced files and `created.txt` lists new files. Rollback restores previous files and removes only recorded new files, then refreshes desktop shortcuts. No reboot is needed.

The already-built **0.1.0-rc1 image does not include this later feature**. Rebuild from the updated source to include it.

## Verification

Live prototype on the actual 480×320 SPI display: − reduced zoom from 100% to 80%, + increased it to 90%, preferences were written, and the same X32 PID remained running. No X/VNC TCP listeners appeared. Closing and reopening restored the saved 90% setting and rendered the editor. The operator subsequently confirmed operation (“all good”). The permanently installed script checksum matches the repository, dependencies and desktop shortcut are present, and saved viewer zoom reads 60%. Connected-console operation and a freshly built image are not tested. Earlier prototype used Xephyr; the scalable version replaces it with Xvfb and GTK-VNC.

References: [GTK-VNC project](https://wiki.gnome.org/Projects/gtk%282d%29vnc), [x11vnc transport documentation](https://github.com/LibVNC/x11vnc/blob/master/x11vnc.1).

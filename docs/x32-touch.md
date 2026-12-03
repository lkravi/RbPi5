# X32 Emergency Touch

Use **X32 Emergency Touch** from the desktop or **X32 Touch** in Event Mode. The regular **X32 Edit** shortcut remains unchanged for HDMI.

The touchscreen shows a scrollable portion of a 1280×800 virtual X desktop at normal pixel size. Use the persistent arrow bar or the thick horizontal/vertical scrollbars to reach controls. Home returns to the upper-left view. Dragging inside X32 can change a fader; pan using the outside navigation controls instead. This is an emergency access aid, not a redesign of the mixer interface.

X32 runs inside a Xephyr nested X server embedded in a GTK3 X11 window (via XWayland on the existing Wayland desktop). The socket must use the X server root visual, not GTK's default visual, to avoid Xephyr BadMatch errors. TCP access to the nested X server is disabled and a private Xauthority cookie protects local access. The display number is allocated by the X server, not hard-coded. Openbox manages dialogs within the nested desktop. No real output mode, touch matrix or audio routing is changed.

## Native zoom

X32 4.4 provides **Resize → Fit current → Window Height** and **Window Width**. These scale the editor itself; the outer arrow bar and scrollbars retain their size. During live testing, reducing the nested editor window height to 500 pixels and selecting Window Height produced approximately 70% scale, showing more channels at once. This was applied only to the isolated emergency instance; the normal editor was unchanged.

New emergency profiles now seed 70% scale, an 820×500 editor window and complete channel banks on disk before X32 launches. Existing emergency preferences are preserved. A close/reopen cycle on the Pi retained the preference-file checksum and the smaller rendered editor. Stylus usability at the smaller scale remains an operator check. No coordinate-based automatic clicking of mixer UI is shipped in the launcher.

## Separate settings and connection

Emergency X32 uses `~/.local/share/tritone/x32-emergency-home/` as its home/config directory. It starts with separate preferences and does not copy the regular editor's remembered mixer connection, scenes or settings. Later emergency-session settings may be remembered there. Normal X32 remains independent. Only one emergency instance is allowed per user.

Connect deliberately in Setup when needed. For operating an existing live mix, choose **Mixer → PC** when synchronizing so the editor receives the console's current state; **PC → Mixer** can overwrite the live mix. Navigation tests were performed disconnected and do not verify control of a real console. Save emergency editor scenes to a deliberate location and back them up separately. The general settings-backup tool does not include this isolated home.

The outer close button asks for confirmation, then closes only the emergency editor, nested window manager and nested display. Unsaved editor changes may be lost. Closing the X32 application itself closes the wrapper. Normal X32 and the desktop remain running.

## Installation and recovery

Official image builds install `xserver-xephyr`, `x11-utils`, `xauth`, `openbox` and GTK3/Python GI, then run `scripts/install-x32-touch`. To update an existing Pi:

```sh
sudo apt-get install --no-install-recommends xserver-xephyr x11-utils xauth openbox python3-gi gir1.2-gtk-3.0
sudo scripts/install-x32-touch /
tritone-desktop
```

Run the launcher as the desktop user. Installer backups live under `/var/backups/tritone-x32-touch/TIMESTAMP`; `previous/` contains replaced files and `created.txt` lists new files. Rollback restores previous files and removes only recorded new files, then refreshes desktop shortcuts. No reboot is needed.

The already-built **0.1.0-rc1 image does not include this later feature**. Rebuild from the updated source to include it.

## Verification

Prototype rendered on the actual 480×320 SPI display with normal X32 still running independently. Visual inspection confirmed the embedded mixer, arrow controls and both thick scrollbars. Operator navigation test is pending. No connected-console changes, fresh-image boot or emergency-mode reboot tests have been performed.

References: [Xephyr embedding](https://xorg.freedesktop.org/releases/X11R7.5/doc/man/man1/Xephyr.1.html), [GTK3 X11 embedding](https://docs.gtk.org/gtk3/class.Socket.html).

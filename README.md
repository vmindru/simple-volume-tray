# Simple Volume Tray

A small X11 tray app with **one volume slider and one Mute/Unmute button**.
Click the speaker icon to open it. Click outside or press Escape to close it.

Controls the current PipeWire default output through `wpctl`, so it follows
output changes between speakers, headphones, and other devices. It does not
select devices or change which output an individual application uses.
Moving the slider preserves the mute state. Volume is limited to 0–100%.

The icon is explicitly off-white for dark trays and coral when muted,
independent of your icon theme. There are no animations. Two icon images are
rendered once at startup. A persistent `pactl subscribe` connection watches
audio changes; there is no periodic audio polling while connected. Slider
updates and audio events are debounced. A lock prevents duplicate instances.

## Requirements

- Linux, X11, Python 3, GTK 3/PyGObject, and SVG support in GdkPixbuf.
- PipeWire with WirePlumber (`wpctl`) and PulseAudio compatibility (`pactl`).
- A system tray host such as `trayer` or `stalonetray`.

This uses GTK 3's deprecated X11 StatusIcon API deliberately to support
lightweight X11 trays. It does not support a native Wayland tray.

## Install on Ubuntu/Debian

```sh
sudo apt install python3 python3-gi gir1.2-gtk-3.0 librsvg2-common wireplumber pulseaudio-utils
git clone https://github.com/vmindru/simple-volume-tray.git
cd simple-volume-tray
python3 install.py
~/.local/bin/simple-volume-tray
```

The installer copies the app under `~/.local/share/simple-volume-tray`, adds
a launcher under `~/.local/bin`, and enables XDG autostart. Run it as your
regular user, without sudo. It does not install system packages or start the
app automatically. Run it again from an updated checkout to upgrade.

For xmonad sessions that already execute `~/.xinitrc`, use this instead:

```sh
python3 install.py --xinitrc
~/.local/bin/simple-volume-tray
```

This adds a marked startup block and disables the XDG autostart entry to avoid
two startup paths. The installer backs up `.xinitrc` before changing it and
preserves other content. Remove any older pasystray startup entry separately.
No xmonad restart is needed to launch the app now.

For a light tray background, use a dark icon:

```sh
~/.local/bin/simple-volume-tray --icon-color '#222222' --muted-color '#c62828'
```

Add the same options to the startup command if you want them on every login.

## Remove

```sh
python3 install.py --uninstall
```

Log out to stop the running instance, or stop its Python process. The source
checkout is retained. The installer removes only its own startup block and
installed files; it leaves other `.xinitrc` commands in place.

## Checks

```sh
python3 -m unittest discover -s tests
python3 -m py_compile simple-volume-tray install.py
```

Desktop verification on Ubuntu 26.04, xmonad/X11, trayer, and PipeWire:
tray embedding, popup layout, default-output reads and writes, and preserved
audio state. Automatic startup is configured; a future login is needed to
verify the full login path. Bluetooth/default-output transitions have not
been exercised.

CPU percentage in the author's top bar is provided separately by Conky's
`${cpu}%` variable. It is not part of this volume app. See
[the Conky example](examples/conky-cpu.md) to reproduce that indicator.

## License

MIT. See [LICENSE](LICENSE).

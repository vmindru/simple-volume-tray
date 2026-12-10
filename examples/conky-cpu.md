# Low overhead CPU percentage in an existing Conky/dzen bar

If your top bar already runs Conky, add its native `${cpu}%` variable to
`conky.text` in `~/.conkyrc`. This reports aggregate CPU usage and avoids a
separate statistics process, shell command, or animated graph.

For a dzen bar using a dark background, prepend this before the battery item:

```text
^fg(green)CPU: ^fg(\#32c0cc)${cpu}%  
```

Keep the existing refresh interval. A one-second interval is adequate for a
numeric CPU indicator; a longer interval reduces refresh frequency further.
Restart the existing stats-bar launcher after changing its configuration.
On the author's xmonad setup this is `~/.xmonad/spawns/conky`; that launcher
stops its old Conky/dzen pair before starting a replacement. Other launchers
may behave differently.

This example is independent of Simple Volume Tray and is not applied by the
installer. Do not start a second Conky instance if the existing bar already
has one.

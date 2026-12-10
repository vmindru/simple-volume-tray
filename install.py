#!/usr/bin/env python3
"""Install or remove Simple Volume Tray for the current user."""
import argparse
from datetime import datetime
from pathlib import Path
import shlex
import shutil

START = '# BEGIN simple-volume-tray (managed by install.py)'
END = '# END simple-volume-tray'


def remove_block(text):
    if START not in text:
        return text
    before, _, tail = text.partition(START)
    if END not in tail:
        raise SystemExit('Incomplete startup block; repair .xinitrc before installing.')
    return before + tail.partition(END)[2].lstrip('\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--xinitrc', action='store_true', help='start from ~/.xinitrc (xmonad) instead of XDG autostart')
    parser.add_argument('--uninstall', action='store_true', help='remove installed files and managed startup block')
    args = parser.parse_args()
    home = Path.home()
    source = Path(__file__).resolve().parent
    appdir = home / '.local/share/simple-volume-tray'
    launcher = home / '.local/bin/simple-volume-tray'
    desktop = home / '.config/autostart/simple-volume-tray.desktop'
    xinitrc = home / '.xinitrc'
    original = xinitrc.read_text() if xinitrc.exists() else ''
    startup = remove_block(original)
    if args.uninstall:
        launcher.unlink(missing_ok=True)
        desktop.unlink(missing_ok=True)
        if appdir.exists():
            shutil.rmtree(appdir)
    else:
        if shutil.which('wpctl') is None or shutil.which('pactl') is None:
            raise SystemExit('Install wireplumber and pulseaudio-utils first (see README).')
        appdir.mkdir(parents=True, exist_ok=True)
        launcher.parent.mkdir(parents=True, exist_ok=True)
        desktop.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / 'simple-volume-tray', appdir / 'app.py')
        launcher.write_text('#!/bin/sh\nexec /usr/bin/python3 ' + shlex.quote(str(appdir / 'app.py')) + ' "$@"\n')
        launcher.chmod(0o755)
        # A quoted Exec argument preserves spaces in the home path.
        exec_path = str(launcher).replace('\\', '\\\\').replace('"', '\\"').replace('`', '\\`').replace('$', '\\$').replace('%', '%%')
        desktop.write_text('[Desktop Entry]\nType=Application\nName=Simple Volume Tray\n'
                           f'Exec="{exec_path}"\nTerminal=false\n'
                           f'Hidden={str(args.xinitrc).lower()}\n')
        if args.xinitrc:
            startup = startup.rstrip() + '\n\n' + START + '\n' + shlex.quote(str(launcher)) + ' &\n' + END + '\n'
    if startup != original:
        if xinitrc.exists():
            backup = xinitrc.with_name('.xinitrc.backup-' + datetime.now().strftime('%Y%m%dT%H%M%S%f'))
            shutil.copy2(xinitrc, backup)
            print('Startup backup:', backup)
        else:
            startup = '#!/bin/sh\n' + startup
        xinitrc.write_text(startup)
    if args.uninstall:
        print('Uninstalled. Log out to stop any running instance.')
    else:
        print('Installed. Start now with:', launcher)
        print('Automatic startup:', '~/.xinitrc' if args.xinitrc else 'XDG autostart')


if __name__ == '__main__':
    main()

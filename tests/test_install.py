"""Exercise install, repeated install, startup migration, and uninstall in isolation."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallerTest(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory(prefix='volume home ') as tmp:
            home = Path(tmp)
            bindir = home / 'bin'
            bindir.mkdir()
            wpctl = bindir / 'wpctl'
            wpctl.write_text('#!/bin/sh\nexit 0\n')
            wpctl.chmod(0o755)
            pactl = bindir / 'pactl'
            pactl.write_text('#!/bin/sh\nexit 0\n')
            pactl.chmod(0o755)
            env = dict(os.environ, HOME=tmp, PATH=str(bindir) + os.pathsep + os.environ['PATH'])
            xinitrc = home / '.xinitrc'
            original = '#!/bin/sh\necho existing-session\n'
            xinitrc.write_text(original)

            def install(*args):
                subprocess.run([sys.executable, str(ROOT / 'install.py'), *args], env=env, check=True, capture_output=True)

            install('--xinitrc')
            first = xinitrc.read_text()
            self.assertIn('echo existing-session', first)
            self.assertEqual(first.count('# BEGIN simple-volume-tray'), 1)
            install('--xinitrc')
            self.assertEqual(first, xinitrc.read_text())
            launcher = home / '.local/bin/simple-volume-tray'
            subprocess.run(['sh', '-n', str(launcher)], check=True)
            self.assertTrue((home / '.local/share/simple-volume-tray/app.py').exists())
            desktop = home / '.config/autostart/simple-volume-tray.desktop'
            self.assertIn('Hidden=true', desktop.read_text())
            install()
            self.assertNotIn('# BEGIN simple-volume-tray', xinitrc.read_text())
            self.assertIn('Hidden=false', desktop.read_text())
            install('--uninstall')
            self.assertFalse(launcher.exists())
            self.assertFalse(desktop.exists())
            self.assertIn('echo existing-session', xinitrc.read_text())


if __name__ == '__main__':
    unittest.main()

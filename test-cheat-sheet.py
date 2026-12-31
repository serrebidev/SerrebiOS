"""Test login and desktop behavior without starting an editor in the user's session."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
overlay = root / 'overlay'
launcher = overlay / 'usr/local/bin/serrebios-cheat-sheet'
sheet = '/usr/local/share/serrebios/SerrebiOS-Cheat-Sheet.txt'
subprocess.run(['python3', root / 'make-cheat-sheet.py', '--check'], check=True)
for folder in ('etc/xdg/autostart', 'usr/local/share/applications'):
    entry = overlay / folder / 'serrebios-cheat-sheet.desktop'
    subprocess.run(['desktop-file-validate', entry], check=True)
    option = ' --login' if 'autostart' in folder else ''
    assert f'Exec=/usr/local/bin/serrebios-cheat-sheet{option}\n' in entry.read_text()
text = (overlay / sheet[1:]).read_text()
assert 'Alt+Shift+D — Dictate' in text
assert 'Ctrl+Alt+N' in text[:600]
with TemporaryDirectory() as tmp:
    home = Path(tmp)
    desktop = home / 'Bureau local'
    desktop.mkdir()
    link = desktop / 'SerrebiOS Cheat Sheet.txt'
    editor = home / 'pluma'
    editor.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
    editor.chmod(0o755)
    env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=tmp, XDG_STATE_HOME=tmp + '/state', PATH=tmp + ':/usr/bin')
    opened = ['--new-window', '+1', sheet]
    def launch(*options):
        return subprocess.check_output(['sh', launcher, *options], env=env, text=True).splitlines()
    def from_menu(folder):
        (home / 'user-dirs.dirs').write_text(f'XDG_DESKTOP_DIR="{folder}"\n')
        assert launch() == opened
    from_menu(desktop)
    assert os.readlink(link) == sheet
    from_menu(desktop)
    assert os.readlink(link) == sheet
    link.unlink()
    link.write_text('personal notes')
    from_menu(desktop)
    assert link.read_text() == 'personal notes'
    from_menu(home)
    assert not (home / link.name).is_symlink()
with TemporaryDirectory() as tmp:
    home = Path(tmp)
    (home / 'Desktop').mkdir()
    (home / 'pluma').write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
    (home / 'pluma').chmod(0o755)
    (home / 'user-dirs.dirs').write_text('XDG_DESKTOP_DIR="$HOME/Desktop"\n')
    env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=tmp, XDG_STATE_HOME=tmp + '/state', PATH=tmp + ':/usr/bin')
    assert launch('--login') == opened
    assert launch('--login') == []
    (home / 'Desktop' / link.name).unlink()
    assert launch('--login') == []
    assert launch() == opened
    # An account from before the first login was remembered has the link already.
    (home / 'state/serrebios/cheat-sheet-shown').unlink()
    assert launch('--login') == []
    assert launch('--login') == []
print('Cheat sheet checks passed')

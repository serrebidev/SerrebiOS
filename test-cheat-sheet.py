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
    assert 'Exec=/usr/local/bin/serrebios-cheat-sheet\n' in entry.read_text()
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
    env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=tmp, PATH=tmp + ':/usr/bin')
    def login(folder):
        (home / 'user-dirs.dirs').write_text(f'XDG_DESKTOP_DIR="{folder}"\n')
        args = subprocess.check_output(['sh', launcher], env=env, text=True)
        assert args.splitlines() == ['--new-window', '+1', sheet]
    login(desktop)
    assert os.readlink(link) == sheet
    login(desktop)
    assert os.readlink(link) == sheet
    link.unlink()
    link.write_text('personal notes')
    login(desktop)
    assert link.read_text() == 'personal notes'
    login(home)
    assert not (home / link.name).is_symlink()
print('Cheat sheet checks passed')

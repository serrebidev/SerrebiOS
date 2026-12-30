#!/usr/bin/python3
"""Build the offline plain-text reference from the same files the image ships."""
import argparse
from configparser import ConfigParser
from pathlib import Path
import re

root = Path(__file__).resolve().parent
overlay = root / 'overlay'
output = overlay / 'usr/local/share/serrebios/SerrebiOS-Cheat-Sheet.txt'


def settings(path):
    ini = ConfigParser(interpolation=None, strict=False)
    ini.read(path, encoding='utf-8')
    return ini


def chord(binding):
    keys = re.findall(r'<([^>]+)>', binding)
    key = binding.rsplit('>', 1)[-1]
    parts = [label for modifier, label in (
        ('Control', 'Ctrl'), ('Alt', 'Alt'), ('Shift', 'Shift'),
        ('Mod4', 'Windows'), ('Super', 'Windows')) if modifier in keys]
    return '+'.join(parts + [key.upper() if len(key) == 1 else key])


def shortcuts():
    keys = settings(overlay / 'etc/dconf/db/distro.d/50-serrebios-keys')
    for section in keys.values():
        if 'binding' in section:
            yield chord(section['binding'].strip("'")) + ' — ' + section['name'].strip("'")


def guide():
    text = (root / 'docs/user-guide.md').read_text()
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)',
                  lambda m: m[1] + (' (' + m[2] + ')' if m[2].startswith('http') else ''), text)
    text = text.replace('**', '').replace(chr(96), '')
    return re.sub(r'^#+ ', '', text, flags=re.M).strip()


def inventory():
    yield 'Technical reference'
    yield 'These are build defaults and source files. Upgrades and hardware can change what is installed or enabled.'
    yield 'Source: https://github.com/serrebidev/SerrebiOS'
    yield 'Package integration: https://github.com/serrebidev/SerrebiOS-Repo-DNF'
    yield '\nDesktop applications and login programs'
    for folder in ('usr/local/share/applications', 'etc/xdg/autostart'):
        yield '\n' + folder
        for path in sorted((overlay / folder).glob('*.desktop')):
            app = settings(path)['Desktop Entry']
            hidden = ' (disabled)' if app.getboolean('Hidden', False) else ''
            yield app['Name'] + hidden + ' — ' + app.get('Comment', path.name)
    yield '\nMATE, Linda, login screen and Evolution defaults'
    for path in sorted((overlay / 'usr/share/glib-2.0/schemas').glob('*.override')):
        for line in path.read_text().splitlines():
            if line and not line.startswith('#'):
                yield line
    for folder in ('system-preset', 'user-preset'):
        yield '\nService defaults — ' + folder
        for path in sorted((overlay / 'usr/lib/systemd' / folder).glob('*.preset')):
            yield from path.read_text().splitlines()
    for name, path in [('Packages added to Fedora MATE', root / 'packages-runtime.txt'),
                       ('Image apps', overlay / 'usr/local/share/serrebios/image-apps')]:
        yield '\n' + name
        for line in path.read_text().splitlines():
            if line.strip():
                yield line.removeprefix('# ')
    yield '\nImage customizations by file'
    yield 'Look up a path under overlay in the source repository. Build scripts are listed last.'
    for base in (overlay, root / 'kiwi'):
        for path in sorted(base.rglob('*')):
            if path.is_file() and path != output:
                yield str(path.relative_to(root))
    yield 'build.sh'


def render():
    quick = (root / 'docs/cheat-sheet.txt').read_text().strip()
    sections = re.findall(r'^## (.+)$', (root / 'docs/user-guide.md').read_text(), re.M)
    return '\n\n'.join([quick, 'Custom shortcuts in MATE Keyboard Shortcuts\n' + '\n'.join(shortcuts()),
                        'Guide topics\nPress Ctrl+F to search, then F3 to move from this list to a section.\n'
                        + '\n'.join(sections), guide(), '\n'.join(inventory())]) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = render()
    if args.check:
        if not output.exists() or output.read_text() != result:
            raise SystemExit('Run python3 make-cheat-sheet.py and commit the refreshed sheet.')
    else:
        output.write_text(result)

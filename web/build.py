#!/usr/bin/env python3
"""Build the static web edition from this folder. Standard library only.

    python3 web/build.py                    writes docs/ for GitHub Pages
    python3 web/build.py --itch FILE.zip    also writes the itch.io upload
"""
import argparse
from pathlib import Path
import zipfile

WEB = Path(__file__).resolve().parent
SHARED = ['app.js', 'i18n.js', 'words.js', 'engine.js', 'style.css', 'examples.json', 'core-0.2.1.zip',
          'LICENSES.txt', *(f's{i}.png' for i in range(6))]
# itch.io appends its own script to index.html, and that script reports to itch.io.
HOSTS = {
    'pages': dict(HOST='GitHub Pages', SCRIPT='', CONNECT=''),
    'itch': dict(HOST='itch.io', SCRIPT=' https://static.itch.io', CONNECT=' https://itch.io'),
}


def files(host):
    page = (WEB / 'index.html').read_text(encoding='utf-8')
    for name, value in HOSTS[host].items():
        if page.count(f'@{name}@') != 1:
            raise SystemExit(f'index.html must contain @{name}@ once')
        page = page.replace(f'@{name}@', value)
    return {'index.html': page.encode(), **{name: (WEB / name).read_bytes() for name in SHARED}}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--itch', type=Path, metavar='FILE.zip')
    args = parser.parse_args()
    docs = WEB.parent / 'docs'
    docs.mkdir(exist_ok=True)
    pages = files('pages') | {'.nojekyll': b''}
    stray = sorted(p.name for p in docs.iterdir() if p.name not in pages and not p.name.startswith('._') and p.name != '.DS_Store')
    if stray:
        raise SystemExit('docs/ has files this build does not own: ' + ', '.join(stray))
    for name, data in pages.items():
        (docs / name).write_bytes(data)
    print(f'docs/: {len(pages)} files, {sum(map(len, pages.values())):,} bytes')
    if args.itch:
        bundle = files('itch')
        with zipfile.ZipFile(args.itch, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name in sorted(bundle):
                info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))  # same input, same archive
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, bundle[name])
        print(f'{args.itch}: {len(bundle)} files, {args.itch.stat().st_size:,} bytes, '
              f'{sum(map(len, bundle.values())):,} unpacked')


if __name__ == '__main__':
    main()

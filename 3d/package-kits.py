"""Repack the two offline source downloads from tracked files in this checkout."""
from pathlib import Path
import json
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=root).decode().split('\0')[:-1]
version = json.loads((root / 'packages/monster-office/package.json').read_text())['version']
two_d = 'downloads/monster-office-kit.zip'
three_d = '3d/monster-office-3d-kit.zip'


def pack(output, names):
    dest = root / output
    staging = dest.with_suffix('.zip.tmp')
    try:
        with ZipFile(staging, 'w') as kit:
            for name in sorted(set(names)):
                path = root / name
                info = ZipInfo(name, (2026, 12, 27, 0, 0, 0))
                info.create_system = 3
                info.external_attr = (0o100755 if name == 'android/gradlew' else 0o100644) << 16
                kit.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
        if staging.stat().st_size >= 100_000_000:
            raise ValueError(f'{output} exceeds the file budget')
        with ZipFile(staging) as kit:
            bad = kit.testzip()
            if bad:
                raise ValueError(f'Invalid entry {bad}')
        staging.replace(dest)
        print(output, dest.stat().st_size, 'bytes')
    finally:
        staging.unlink(missing_ok=True)


pack(two_d, ['LICENSE', 'README.md'] + [f for f in files if f.startswith('avatar/')])
# Keep the original 37 MiB loft snapshot and video files as individual
# downloads. The generator and all of the art needed to rebuild them remain.
sources = [f for f in files if not f.startswith('downloads/')
           and f not in (three_d, 'office/workroom.blend', 'PROGRESS.md')
           and not f.endswith('.mp4')]
pack(three_d, sources + [two_d, f'downloads/monster-office-{version}.tgz',
                        'downloads/monster-office-workroom.html',
                        'downloads/monster-office-studio.html'])

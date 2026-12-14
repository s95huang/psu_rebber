"""Assemble English release archives from the working directory with Python 3.10+."""
from pathlib import Path
import hashlib
import re
import shutil
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]
VERSION = 'v1.0.0-rc.1'
DEST = ROOT / 'release' / VERSION
STAMP = (2026, 12, 14, 0, 0, 0)
DOCS = sorted(f.relative_to(ROOT).as_posix() for f in (ROOT / "docs").rglob("*")
              if f.suffix in {".md", ".txt"})
PAGES = ['src/viewer/index.html', 'src/viewer/seasons.html', 'src/viewer/gallery.html']
CLIPS = ['previews/films/' + name for name in
         ['Reber_Back_to_Class.mp4', 'Reber_Four_Seasons.mp4', 'Interior.mp4']]
SHOTS = ['across', 'along', 'aerial', 'corner', 'entrance', 'window']
MODULES = """ambience build_reber classroom commons export_audio gaze hallway landscape_detail lecture_board
lecture_seating lecturer lobby lot_context packed_assets parking_cars prepare_release reber_metadata render_parking
render_stills render_tour seasonal_trees seasons select_gpu students vegetation verify_reber
winter worn_surfaces""".split()
TEXT = {'.md', '.py', '.html', '.txt'}
CJK = re.compile(r'[\u3400-\u9fff\uf900-\ufaff]', re.I)


def write_zip(path, files, *, viewer=False):
    """Exclude reference photography and composite images from every archive."""
    prefix = path.stem + '/'
    temp = path.with_suffix('.zip.tmp')
    with ZipFile(temp, 'w') as archive:
        for name in sorted(files):
            src = ROOT / name
            if not src.is_file() or src.is_symlink() or not src.resolve().is_relative_to(ROOT):
                raise ValueError(f'Invalid source file: {name}')
            if name.startswith(('assets/', 'references/')) or name.endswith('comparison.png'):
                raise ValueError(f'Research material in release: {name}')
            member = Path(name).name if viewer and name in PAGES else name
            item = ZipInfo(prefix + member, date_time=STAMP)
            item.external_attr = 0o100644 << 16
            if src.suffix in TEXT:
                data = src.read_text(encoding='utf-8')
                if CJK.search(data):
                    raise ValueError(f'Untranslated text in {name}')
                if viewer and name in PAGES:
                    data = data.replace('../../previews/', 'previews/').replace('../../docs/', 'docs/')
                if viewer and name == 'src/viewer/gallery.html':
                    data, count = re.subn(r'<a data-reference [^>]+>[^<]+</a>', '', data)
                    if count != 2 or 'data-reference' in data:
                        raise ValueError('Check gallery reference links')
                archive.writestr(item, data.encode(), compress_type=ZIP_DEFLATED)
            else:
                item.compress_type = ZIP_STORED
                with src.open('rb') as infile, archive.open(item, 'w') as outfile:
                    shutil.copyfileobj(infile, outfile, 1024 * 1024)
    with ZipFile(temp) as check:
        if check.testzip() or len(check.namelist()) != len(set(files)):
            raise ValueError(f'Invalid archive: {path.name}')
    temp.replace(path)
    print(path.name, len(files), 'files', path.stat().st_size, 'bytes')


def sha256(file):
    digest = hashlib.sha256()
    with file.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    stills = sorted(f.relative_to(ROOT).as_posix() for f in (ROOT/'previews').glob('[0-9][0-9]_*.png'))
    if [int(Path(name).name[:2]) for name in stills] != list(range(1, 31)):
        raise ValueError('Expected 30 numbered stills')
    stills.extend(f'previews/parking/{shot}.png' for shot in SHOTS)
    source = ['src/' + name + '.py' for name in MODULES]
    source += PAGES + ['src/viewer/interior.html', 'src/viewer/parking.html']
    packages = {
        'Viewer': PAGES + CLIPS + stills,
        'Blender': ['blender/Reber_Building.blend'] + source,
        'Source': source,
    }
    outputs = []
    for label, names in packages.items():
        target = DEST / f'Reber-{label}-{VERSION}.zip'
        write_zip(target, names + DOCS, viewer=label == 'Viewer')
        outputs.append(target)
    notes = DEST / 'RELEASE_NOTES.md'
    shutil.copyfile(ROOT / 'docs' / notes.name, notes)
    outputs.append(notes)
    (DEST / 'SHA256SUMS.txt').write_text(
        ''.join(f'{sha256(path)}  {path.name}\n' for path in outputs), encoding='ascii')


if __name__ == '__main__':
    main()

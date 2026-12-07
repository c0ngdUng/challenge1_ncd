"""Build an InfinityFree htdocs bundle without credentials or private data.

Run: python scripts/package-infinityfree.py
Output: ../challenge1_NguyenCongDung_InfinityFree.zip
"""
from pathlib import Path
from shutil import copy2, copytree
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / 'challenge1_NguyenCongDung_InfinityFree.zip'

with TemporaryDirectory(prefix='challenge1_infinityfree_') as temporary:
    htdocs = Path(temporary) / 'htdocs'
    htdocs.mkdir()
    index = (ROOT / 'public/index.php').read_text(encoding='utf-8')
    before = "require dirname(__DIR__).'/app/bootstrap.php';"
    assert index.count(before) == 1
    (htdocs / 'index.php').write_text(
        index.replace(before, "require __DIR__.'/app/bootstrap.php';"), encoding='utf-8'
    )
    copytree(ROOT / 'public/assets', htdocs / 'assets')
    for directory in ('app', 'views'):
        copytree(ROOT / directory, htdocs / directory)
        (htdocs / directory / '.htaccess').write_text('Deny from all\n', encoding='ascii')
    (htdocs / 'config').mkdir()
    copy2(ROOT / 'config/config.example.php', htdocs / 'config/local.example.php')
    (htdocs / 'config/.htaccess').write_text('Deny from all\n', encoding='ascii')
    for directory in ('storage', 'storage/assignments', 'storage/submissions', 'storage/challenges'):
        (htdocs / directory).mkdir(exist_ok=True)
    (htdocs / 'storage/.htaccess').write_text('Deny from all\n', encoding='ascii')
    (htdocs / '.htaccess').write_text('Options -Indexes\nDirectoryIndex index.php\n', encoding='ascii')
    (Path(temporary) / 'TRIEN_KHAI.txt').write_text(
        '1. Upload NOI DUNG thu muc htdocs/ vao htdocs cua InfinityFree.\n'
        '2. Tao MySQL database trong control panel, import schema.sql roi seed.sql tu repository.\n'
        '3. Tao htdocs/config/local.php tu local.example.php; dien db_host, '
        'db_name, db_user, db_password do InfinityFree cap.\n'
        '4. De base_path rong, storage_path=dirname(__DIR__).\'/storage\', '
        'cookie_secure=true.\n'
        '5. Bat SSL, kiem tra 4 tai khoan va cac URL /app/, /config/, /storage/ '
        'deu bi chan.\n'
        '6. Gioi han file tren InfinityFree co the la 10 MB; ung dung gioi han '
        '10 MB cho bai tap/bai nop va 1 MB cho challenge.\n', encoding='utf-8'
    )
    with ZipFile(OUT, 'w', ZIP_DEFLATED) as archive:
        for path in sorted(Path(temporary).rglob('*')):
            if path.is_file():
                archive.write(path, path.relative_to(temporary).as_posix())

print(f'Created {OUT} ({OUT.stat().st_size} bytes)')

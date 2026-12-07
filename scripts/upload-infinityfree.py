"""Upload the prepared htdocs bundle via explicit FTP over TLS.

Required environment variables: IF_FTP_HOST, IF_FTP_USER, IF_FTP_PASSWORD,
IF_REMOTE_HTDOCS, IF_DB_HOST, IF_DB_NAME, IF_DB_USER, IF_DB_PASSWORD.
This script never deletes remote files and never writes DB credentials to disk.
Create/import the MySQL database in InfinityFree before running it.
"""
import io
import os
import ssl
from ftplib import FTP_TLS, error_perm
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT.parent / 'challenge1_NguyenCongDung_InfinityFree.zip'
REQUIRED = (
    'IF_FTP_HOST', 'IF_FTP_USER', 'IF_FTP_PASSWORD', 'IF_REMOTE_HTDOCS',
    'IF_DB_HOST', 'IF_DB_NAME', 'IF_DB_USER', 'IF_DB_PASSWORD',
)
missing = [key for key in REQUIRED if not os.environ.get(key)]
if missing:
    raise SystemExit('Missing environment variables: ' + ', '.join(missing))


def php_quote(value: str) -> str:
    if any(ord(ch) < 32 for ch in value):
        raise ValueError('Control characters are not allowed in configuration')
    return "'" + value.replace('\\', '\\\\').replace("'", "\\'") + "'"


def ensure_dir(ftp: FTP_TLS, path: str) -> None:
    current = ftp.pwd()
    try:
        ftp.mkd(path)
    except error_perm as exc:
        try:
            ftp.cwd(path)
        except error_perm:
            raise exc
        finally:
            ftp.cwd(current)


config = "<?php\ndeclare(strict_types=1);\nreturn [\n"
config += "  'db_host' => " + php_quote(os.environ['IF_DB_HOST']) + ",\n"
config += "  'db_port' => 3306,\n"
config += "  'db_name' => " + php_quote(os.environ['IF_DB_NAME']) + ",\n"
config += "  'db_user' => " + php_quote(os.environ['IF_DB_USER']) + ",\n"
config += "  'db_password' => " + php_quote(os.environ['IF_DB_PASSWORD']) + ",\n"
config += "  'base_path' => '',\n  'storage_path' => dirname(__DIR__).'/storage',\n"
config += "  'cookie_secure' => true,\n  'app_name' => 'Lớp Mình',\n];\n"

remote_root = os.environ['IF_REMOTE_HTDOCS'].rstrip('/')
if not remote_root.endswith('/htdocs') and remote_root != 'htdocs':
    raise SystemExit('IF_REMOTE_HTDOCS must point to an htdocs folder')

with ZipFile(ARCHIVE) as archive, FTP_TLS(context=ssl.create_default_context()) as ftp:
    ftp.connect(os.environ['IF_FTP_HOST'], 21, timeout=30)
    ftp.login(os.environ['IF_FTP_USER'], os.environ['IF_FTP_PASSWORD'])
    ftp.prot_p()
    ftp.cwd(remote_root)
    names = [name for name in archive.namelist() if name.startswith('htdocs/')]
    files = [name for name in names if not name.endswith('/')]
    for directory in ('app', 'views', 'config', 'storage', 'storage/assignments',
                      'storage/submissions', 'storage/challenges', 'assets'):
        ensure_dir(ftp, directory)
    for name in files:
        relative = name.removeprefix('htdocs/')
        if relative == 'index.php':
            continue
        ftp.storbinary('STOR ' + relative, io.BytesIO(archive.read(name)))
        print('Uploaded', relative)
    ftp.storbinary('STOR config/local.php', io.BytesIO(config.encode('utf-8')))
    ftp.storbinary('STOR index.php', io.BytesIO(archive.read('htdocs/index.php')))
    ftp.quit()
print('Upload complete. Verify HTTPS, login and private URL access before submitting.')

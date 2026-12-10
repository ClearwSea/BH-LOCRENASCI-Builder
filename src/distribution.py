"""Multi-version Windows builder base & main-package distribution tool.

Preserves full backward compatibility with BH2017-base / BH2017-main (host_api=1)
while supporting BH-LOCRENASCI-main packages for bh3-2018 and future versions.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import struct
import zipfile


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def toolchain_id(source):
    with zipfile.ZipFile(source) as archive:
        rows = sorted((i.filename.split('/tools/', 1)[1], i.file_size, i.CRC)
                      for i in archive.infolist() if '/tools/' in i.filename and not i.is_dir())
    return 'windows-x64-' + hashlib.sha256(encoded(rows)).hexdigest()[:16]


def main_package(app, output, version, tools, *, fmt='BH-LOCRENASCI-main', project=None, display_name=None):
    rows = []
    app = Path(app).resolve()
    output = Path(output).resolve()
    with zipfile.ZipFile(output, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(app.rglob('*')):
            relative = path.relative_to(app)
            if not path.is_file() or '__pycache__' in relative.parts or path.suffix in ('.pyc', '.pyo'):
                continue
            posix = relative.as_posix()
            if ('.gradle' in relative.parts or '.pytest_cache' in relative.parts
                    or posix.startswith(('src/android-server-probe/build/', 'src/android-server-probe/app/build/',
                                         'probe/android-server-probe/build/', 'probe/android-server-probe/app/build/'))
                    or (posix.startswith('src/tests/') and path.suffix == '.log')):
                continue
            if any(p in ('.git', 'user-data', 'work', 'inputs', 'dist', '.local-cache') for p in relative.parts) or path.suffix in ('.jks', '.keystore', '.password'):
                raise ValueError('Source export contains private or generated files: ' + str(relative))
            raw = path.read_bytes()
            name = 'app/' + posix
            rows.append(dict(path=name, size=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
            archive.writestr(name, raw)
        if 'app/launch_gui.py' not in {r['path'] for r in rows}:
            raise ValueError('Source export is missing launch_gui.py')
        manifest = dict(format=fmt, schema=1, version=version, host_api=1, toolchain_id=tools, files=rows)
        if fmt == 'BH-LOCRENASCI-main':
            if not project:
                raise ValueError('--project is required for BH-LOCRENASCI-main')
            manifest['project'] = project
            if display_name:
                manifest['display_name'] = display_name
        archive.writestr('main-manifest.json', encoded(manifest))
    return dict(files=len(rows), bytes=output.stat().st_size, format=fmt, version=version)


def copy_member(source, raw, target, item):
    """Preserve existing compressed tool/source/license bytes exactly."""
    info = copy.copy(item)
    if info.flag_bits not in (0, 2048):
        raise ValueError('Unsupported ZIP flags')
    raw.seek(item.header_offset)
    header = struct.unpack('<4s5H3I2H', raw.read(30))
    if header[0] != b'PK\x03\x04':
        raise ValueError('Invalid ZIP header')
    length = 30 + header[-2] + header[-1] + item.compress_size
    raw.seek(item.header_offset)
    info.header_offset = target.fp.tell()
    while length:
        block = raw.read(min(length, 8 * 1024 * 1024))
        if not block:
            raise ValueError('Truncated source ZIP')
        target.fp.write(block)
        length -= len(block)
    target.filelist.append(info)
    target.NameToInfo[info.filename] = info
    target._didModify = True
    target.start_dir = target.fp.tell()


def _existing_toolchain_id(source):
    with zipfile.ZipFile(source) as old:
        names = set(old.namelist())
        root = old.infolist()[0].filename.split('/')[0] + '/'
        manifest_name = root + 'base-manifest.json'
        if manifest_name not in names:
            return None
        manifest = json.loads(old.read(manifest_name).decode('utf-8'))
        required_prefixes = (
            root + 'tools/python/python.exe',
            root + 'tools/ffmpeg/ffmpeg.exe',
            root + 'tools/zig/zig.exe',
        )
        for req in required_prefixes:
            if req not in names:
                raise ValueError('Base source ZIP missing required toolchain binary: ' + req)
        return manifest.get('toolchain_id')


def base_package(source, output, host, launcher):
    identity = _existing_toolchain_id(source) or toolchain_id(source)
    with zipfile.ZipFile(source) as old, source.open('rb') as raw, zipfile.ZipFile(
            output, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as new:
        root = old.infolist()[0].filename.split('/')[0] + '/'
        for item in old.infolist():
            relative = item.filename[len(root):]
            if (relative.startswith('app/') or relative in ('app', 'README.md', 'CHANGELOG.md', 'builder_host.py', 'base-manifest.json')
                    or (relative.endswith('.exe') and '/' not in relative)):
                continue
            copy_member(old, raw, new, item)
        new.writestr(root + 'builder_host.py', Path(host).read_bytes())
        new.writestr(root + '构建器.exe', Path(launcher).read_bytes())
        new.writestr(root + 'base-manifest.json', encoded(dict(
            format='BH2017-base',
            builder='BH-LOCRENASCI-Builder',
            supported_main_formats=['BH2017-main', 'BH-LOCRENASCI-main'],
            schema=1,
            host_api=1,
            toolchain_id=identity,
        )))
        new.writestr(root + 'README.md', (
            '# BH-LOCRENASCI 通用离线构建器基础包\n\n'
            '解压后运行 `构建器.exe`，从对应版本子仓库下载并导入构建主包 ZIP（支持 2017 / 2018 等版本），再打开构建界面。\n'
            '工具链不变时只需更新或切换主包。补充资源包 ZIP 与原版客户端在各版本构建界面独立选择。\n'
            '`user-data/` 中的设置、日志和签名密钥请妥善保留。\n'
        ))
    return dict(toolchain_id=identity, bytes=Path(output).stat().st_size)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--app', type=Path)
    parser.add_argument('--tools-from', type=Path)
    parser.add_argument('--base-manifest', type=Path)
    parser.add_argument('--main-only', action='store_true')
    parser.add_argument('--base-only', action='store_true')
    parser.add_argument('--launcher', type=Path)
    parser.add_argument('--host', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--version')
    parser.add_argument('--format', default='BH-LOCRENASCI-main', choices=['BH2017-main', 'BH-LOCRENASCI-main'])
    parser.add_argument('--project')
    parser.add_argument('--display-name')
    parser.add_argument('--main-filename')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    result = {}
    if args.main_only:
        if not args.base_manifest or not args.app or not args.version:
            parser.error('--main-only requires --base-manifest, --app and --version')
        base = json.loads(args.base_manifest.read_bytes())
        if base.get('format') != 'BH2017-base' or base.get('schema') != 1 or base.get('host_api') != 1:
            parser.error('Unsupported base manifest')
        identity = base['toolchain_id']
    else:
        if not all((args.tools_from, args.host, args.launcher)):
            parser.error('Base packaging requires --tools-from, --host and --launcher')
        identity = toolchain_id(args.tools_from)
        result['base'] = base_package(
            args.tools_from,
            args.output / 'BH-LOCRENASCI-Builder-Base-Windows-x64.zip',
            args.host,
            args.launcher,
        )
    if not args.base_only:
        if not args.app or not args.version:
            parser.error('Main packaging requires --app and --version')
        fname = args.main_filename or f'{args.project or "BH2017"}-Builder-Main-v{args.version}.zip'
        result['main'] = main_package(
            args.app,
            args.output / fname,
            args.version,
            identity,
            fmt=args.format,
            project=args.project,
            display_name=args.display_name,
        )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()

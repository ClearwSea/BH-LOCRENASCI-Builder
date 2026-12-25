"""Multi-version Windows builder base & main-package distribution tool.

Preserves full backward compatibility with BH2017-base / BH2017-main (host_api=1)
while supporting BH-LOCRENASCI-main packages for bh3-2018 and future versions.
"""
import argparse
import copy
import hashlib
import json
import io
from email.parser import BytesParser
from pathlib import Path
import struct
import sys
import zipfile


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def tools_identity(infos):
    rows = sorted((i.filename.split('/tools/', 1)[1], i.file_size, i.CRC)
                  for i in infos if '/tools/' in i.filename and not i.is_dir())
    return 'windows-x64-' + hashlib.sha256(encoded(rows)).hexdigest()[:16]


def toolchain_id(source):
    with zipfile.ZipFile(source) as archive:
        return tools_identity(archive.infolist())


def release_reminder(app=None):
    """Release-time guidance only. No module discovery or runtime coupling in the host."""
    if app is None:
        print('[Base 发版] 复核 2018 主包的普通与工程模式，保留 host_api、双架构及 user-data。'
              '魔术手观测模块独立安装，勿并入 Base。见 docs/main-package-contract.md。', file=sys.stderr)
        return
    root = Path(app) / 'src/packager24'
    entries = (root / '__main__.py', root / 'desktop.py', root / 'build.py')
    advertised = [p.is_file() and b'magichand' in p.read_bytes().lower() for p in entries]
    bridge = root / 'observation'
    if not any(advertised) and not bridge.exists():
        print('[bh3-2018] 这是未声明魔术手工程模式的主包。旧版可继续打包，新版请核对游戏侧导出清单。',
              file=sys.stderr)
        return
    if not all(advertised) or not (bridge / '__init__.py').is_file():
        raise ValueError('Incomplete B24 engineering mode: check CLI, desktop, build and observation export')
    print('[bh3-2018] 检出工程模式入口。发版前核对当前源码清单、无模块普通包与双架构观测包。'
          '观测模块和独立签名留在本机。', file=sys.stderr)


def main_package(app, output, version, tools, *, fmt='BH-LOCRENASCI-main', project=None, display_name=None, supported_abis=None, host_mode=None):
    rows = []
    app = Path(app).resolve()
    output = Path(output).resolve()
    if project == 'bh3-2018':
        release_reminder(app)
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
        if supported_abis is not None:
            manifest['supported_abis'] = list(supported_abis)
        if host_mode is not None:
            if host_mode not in ('source', 'prebuilt'):
                raise ValueError('Unsupported host_mode: ' + str(host_mode))
            manifest['host_mode'] = host_mode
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


def _dual_overlay(source, tools):
    """Only add locked inputs to the exact released v1.0.0 archive."""
    lock = json.loads(Path(__file__).with_name('x86-dependencies.json').read_bytes())
    with source.open('rb') as f:
        digest = hashlib.sha256()
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            digest.update(block)
    if digest.hexdigest() != lock['source_sha256'] or _existing_toolchain_id(source) != lock['legacy_id']:
        raise ValueError('Expected the pinned v1.0.0 base ZIP')
    gradle = 'android/gradle/gradle-8.9/'
    repo = gradle + 'bh-x86-maven/'
    added = {gradle+'init.d/bh-x86.gradle': Path(__file__).with_name('bh-x86.gradle').read_bytes()}
    for item in lock['files']:
        path = item['path']
        raw = (tools / path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != item['sha256']:
            raise ValueError('Dependency checksum mismatch: ' + path)
        added[path] = raw
        if not path.startswith('wheelhouse/'):
            added[repo + item['url'].split('/maven2/')[1]] = raw
    # Resolve the POMs and standard library from the pinned ARM archive.
    # No dependency on machine-specific module-artifact.bin records.
    with zipfile.ZipFile(source) as z:
        root = z.namelist()[0].split('/')[0] + '/tools/'
        for group, artifact, version in [('com.chaquo.python', 'target', '3.11.17-0'),
                                         ('com.chaquo.python.runtime', 'chaquopy', '17.2.0'),
                                         ('com.chaquo.python.runtime', 'libchaquopy_java', '17.2.0')]:
            module = f'{artifact}/{version}/'
            prefix = root + 'android/gradle-user/caches/modules-2/files-2.1/' + group + '/' + module
            suffixes = ['.pom', '-stdlib-pyc.zip'] if artifact == 'target' else ['.pom']
            for suffix in suffixes:
                filename = artifact + '-' + version + suffix
                name, = [n for n in z.namelist() if n.startswith(prefix) and n.endswith('/'+filename)]
                added[repo + group.replace('.', '/') + '/' + module + filename] = z.read(name)
    return lock, added


def _wheel_notices(new, root, inventory, filename, data):
    notices = []
    with zipfile.ZipFile(io.BytesIO(data)) as wheel:
        metadata, = [n for n in wheel.namelist() if n.endswith('.dist-info/METADATA')]
        fields = BytesParser().parsebytes(wheel.read(metadata))
        for n in wheel.namelist():
            if not n.endswith('/') and Path(n).name.lower().startswith(('license', 'notice', 'copying')):
                name = 'LICENSES/packages/android-python/' + filename + '/' + n
                new.writestr(root + name, wheel.read(n))
                notices.append(name)
    inventory['android_python_wheels'].append(dict(wheel=filename, name=fields['Name'],
        version=fields['Version'], license=fields.get('License', ''), notices=notices))


def base_package(source, output, host, launcher, *, x86_tools=None):
    release_reminder()
    inherited = _existing_toolchain_id(source)
    identity = inherited or toolchain_id(source)
    extra = {}
    if x86_tools is not None:
        lock, added = _dual_overlay(source, x86_tools)
    with zipfile.ZipFile(source) as old, source.open('rb') as raw, zipfile.ZipFile(
            output, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as new:
        root = old.infolist()[0].filename.split('/')[0] + '/'
        if x86_tools is not None:
            inventory = json.loads(old.read(root + 'THIRD-PARTY-INVENTORY.json'))
        for item in old.infolist():
            relative = item.filename[len(root):]
            if (relative.startswith('app/') or relative in ('app', 'README.md', 'CHANGELOG.md', 'builder_host.py', 'base-manifest.json')
                    or (relative.endswith('.exe') and '/' not in relative)):
                continue
            if x86_tools is not None and relative == 'THIRD-PARTY-INVENTORY.json':
                continue
            copy_member(old, raw, new, item)
        if x86_tools is not None:
            for path, data in sorted(added.items()):
                name = root + 'tools/' + path
                if name in new.NameToInfo:
                    raise ValueError('Overlay would replace an existing tool: ' + path)
                new.writestr(name, data)
                if path.endswith('.whl'):
                    _wheel_notices(new, root, inventory, Path(path).name, data)
            identity = tools_identity(new.infolist())
            if identity == lock['legacy_id']:
                raise ValueError('Expected distinct toolchain identities')
            new.writestr(root + 'THIRD-PARTY-INVENTORY.json', encoded(inventory))
            new.writestr(root + 'x86-dependencies.json', encoded(lock))
            extra = dict(base_version='1.1.1', supported_abis=['armeabi-v7a', 'x86'],
                         compatible_toolchain_ids=[lock['legacy_id']],
                         x86_files={p: hashlib.sha256(b).hexdigest() for p, b in sorted(added.items())})
        elif inherited:
            # Preserve the capabilities on a host-only refresh.
            previous = json.loads(old.read(root + 'base-manifest.json'))
            for key in ('base_version', 'supported_abis', 'compatible_toolchain_ids', 'x86_files'):
                if key in previous:
                    extra[key] = previous[key]
        if extra.get('base_version') in ('1.1.0', '1.1.1') and 'x86' in extra.get('supported_abis', []):
            extra['base_version'] = '1.1.2'
        new.writestr(root + 'builder_host.py', Path(host).read_bytes())
        new.writestr(root + '构建器.exe', Path(launcher).read_bytes())
        new.writestr(root + 'base-manifest.json', encoded(dict(
            format='BH2017-base',
            builder='BH-LOCRENASCI-Builder',
            supported_main_formats=['BH2017-main', 'BH-LOCRENASCI-main'],
            schema=1,
            host_api=1,
            toolchain_id=identity, **extra,
        )))
        note = ('本底座包含 A32 和 X86 离线依赖。可选目标由各版本主包提供。旧主包沿用 A32。\n'
                if 'x86' in extra.get('supported_abis', []) else '')
        new.writestr(root + 'README.md', (
            '# BH-LOCRENASCI 通用离线构建器基础包\n\n' + note +
            '解压后运行 `构建器.exe`，从对应版本子仓库下载并导入构建主包 ZIP（支持 2017 / 2018 等版本），再打开构建界面。\n'
            '工具链不变时只需更新或切换主包。补充资源包 ZIP 与原版客户端在各版本构建界面独立选择。\n'
            '`user-data/` 中的设置、日志和签名密钥请妥善保留。\n'
        ))
    return dict(toolchain_id=identity, bytes=Path(output).stat().st_size)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--app', type=Path)
    parser.add_argument('--tools-from', type=Path)
    parser.add_argument('--x86-tools', type=Path, help='Pinned x86 additions for the v1.0.0 source ZIP')
    parser.add_argument('--supported-abis', nargs='+', choices=['armeabi-v7a', 'x86'])
    parser.add_argument('--host-mode', choices=['source', 'prebuilt'])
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
    if args.main_only and (args.base_only or args.x86_tools):
        parser.error('--main-only cannot change the base')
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
        result['base'] = base_package(
            args.tools_from,
            args.output / 'BH-LOCRENASCI-Builder-Base-Windows-x64.zip',
            args.host,
            args.launcher, x86_tools=args.x86_tools,
        )
        identity = result['base']['toolchain_id']
        with zipfile.ZipFile(args.output / 'BH-LOCRENASCI-Builder-Base-Windows-x64.zip') as archive:
            base = json.loads(archive.read(next(n for n in archive.namelist() if n.endswith('/base-manifest.json'))))
    if not args.base_only:
        if not args.app or not args.version:
            parser.error('Main packaging requires --app and --version')
        if args.supported_abis and (len(set(args.supported_abis)) != len(args.supported_abis)
                                    or not set(args.supported_abis) <= set(base.get('supported_abis', ['armeabi-v7a']))):
            parser.error('Requested ABIs are duplicated or unsupported by the base')
        fname = args.main_filename or f'{args.project or "BH2017"}-Builder-Main-v{args.version}.zip'
        result['main'] = main_package(
            args.app,
            args.output / fname,
            args.version,
            identity,
            fmt=args.format,
            project=args.project,
            display_name=args.display_name, supported_abis=args.supported_abis,
            host_mode=args.host_mode,
        )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()

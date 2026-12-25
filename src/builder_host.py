"""Offline multi-version main-package host and launcher for BH-LOCRENASCI-Builder.

Backward compatible with BH2017-main (V0.3.2+) and supports BH-LOCRENASCI-main
packages (such as bh3-2018 and future versions) on the shared offline toolchain.
"""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
import zipfile

HOST_API = 1
ARM32 = 'armeabi-v7a'
ABIS = (ARM32, 'x86')
LEGACY_TOOLCHAIN = 'windows-x64-6a5f8789cabcc3c4'
MAX_BYTES = 128 * 1024 * 1024
SUPPORTED_MAIN_FORMATS = ('BH2017-main', 'BH-LOCRENASCI-main')
VERSION_RE = re.compile(r'[0-9]+\.[0-9]+\.[0-9]+(?:-[a-zA-Z0-9.-]+)?')
PROJECT_RE = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9._-]{0,47}')
IDENTITY_RE = re.compile(r'(?:[a-zA-Z0-9][a-zA-Z0-9._-]{0,47}-)?[0-9]+\.[0-9]+\.[0-9]+(?:-[a-zA-Z0-9.-]+)?-[0-9a-f]{64}')


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(temporary, path)


def safe_name(name):
    parts = PurePosixPath(name).parts
    if not name or '\\' in name or ':' in name or name.startswith('/') or any(
            p in ('.', '..') or p.endswith((' ', '.')) for p in name.split('/')):
        raise ValueError('主包包含无效路径：' + name)
    if len(parts) < 2 or parts[0] != 'app':
        raise ValueError('主包只能包含 app 目录：' + name)
    return name


def describe_manifest(manifest):
    fmt = manifest.get('format')
    version = manifest.get('version', '?')
    if fmt == 'BH2017-main':
        project = manifest.get('project') or 'bh3-2017'
        display = manifest.get('display_name') or '崩坏3·2017 (1.9)'
    else:
        project = manifest.get('project') or 'unknown'
        display = manifest.get('display_name') or project
    return f'{display} · v{version}'


def compute_identity(manifest, manifest_raw):
    digest = hashlib.sha256(manifest_raw).hexdigest()
    version = manifest['version']
    if manifest.get('format') == 'BH2017-main':
        return f'{version}-{digest}'
    project = manifest['project']
    return f'{project}-{version}-{digest}'


def validate_toolchain(manifest, base):
    installed = read(base / 'base-manifest.json')
    required = manifest.get('toolchain_id')
    targets = manifest.get('supported_abis', [ARM32])
    available = installed.get('supported_abis', [ARM32])
    for values in (targets, available):
        if (not isinstance(values, list) or not values or any(v not in ABIS for v in values)
                or len(set(values)) != len(values)):
            raise ValueError('架构清单无效')
    # Only the pinned 1.0.0 ARM contract can cross the toolchain boundary.
    host_mode = manifest.get('host_mode', 'source')
    if host_mode not in ('source', 'prebuilt'):
        raise ValueError('未知宿主模式：' + str(host_mode))
    legacy = (installed.get('base_version') in ('1.1.0', '1.1.1', '1.1.2') and required == LEGACY_TOOLCHAIN
              and targets == [ARM32] and installed.get('compatible_toolchain_ids') == [LEGACY_TOOLCHAIN])
    if not isinstance(required, str) or not required or (required != installed['toolchain_id'] and not legacy):
        raise ValueError('工具链版本不匹配，请使用该主包要求的基础包：' + str(required))
    if not set(targets) <= set(available) or ('x86' in targets and required == LEGACY_TOOLCHAIN):
        raise ValueError('此主包需要支持 x86 的新版基础包')
    if 'x86' in targets and host_mode != 'prebuilt':
        files = installed.get('x86_files')
        if not isinstance(files, dict) or not files:
            raise ValueError('基础包缺少 x86 依赖清单')
        for name, expected in files.items():
            path = base / 'tools' / name
            if (not path.resolve().is_relative_to((base / 'tools').resolve()) or not path.is_file()
                    or hashlib.sha256(path.read_bytes()).hexdigest() != expected):
                raise ValueError(
                    'x86 依赖缺失或校验失败：' + name
                    + '\n请先保留 user-data 与签名密钥，再将原底座 ZIP 重新解压到短路径（例如 C:\\B\\构建器.exe）。'
                )


def validate_manifest(manifest, base):
    fmt = manifest.get('format')
    if fmt not in SUPPORTED_MAIN_FORMATS or manifest.get('schema') != 1:
        raise ValueError('请选择受支持的构建主包 ZIP（BH2017-main 或 BH-LOCRENASCI-main）')
    if not VERSION_RE.fullmatch(manifest.get('version', '')):
        raise ValueError('主包版本无效')
    if fmt == 'BH-LOCRENASCI-main':
        project = manifest.get('project', '')
        if not PROJECT_RE.fullmatch(project):
            raise ValueError('主包缺少有效的 project 标识')
    if type(manifest.get('host_api')) is not int or manifest['host_api'] != HOST_API:
        raise ValueError('此主包需要更新构建器基础包')
    validate_toolchain(manifest, base)
    rows = manifest.get('files')
    if not isinstance(rows, list) or not 1 <= len(rows) <= 10000:
        raise ValueError('主包文件清单无效')
    seen, total = set(), 0
    for row in rows:
        name = safe_name(row['path'])
        if name.casefold() in seen or type(row['size']) is not int or row['size'] < 0 or not re.fullmatch('[0-9a-f]{64}', row['sha256']):
            raise ValueError('主包文件清单重复或损坏')
        seen.add(name.casefold())
        total += row['size']
    if total > MAX_BYTES or 'app/launch_gui.py' not in {r['path'] for r in rows}:
        raise ValueError('主包大小或入口无效')
    return rows


def state_path(base):
    return base / 'user-data/main-package.json'


def package_dir(base, identity):
    if not IDENTITY_RE.fullmatch(identity or ''):
        raise ValueError('已导入主包的标识无效')
    return base / 'packages' / identity


def verify_installed(base, identity):
    path = package_dir(base, identity)
    manifest = read(path / 'main-manifest.json')
    rows = validate_manifest(manifest, base)
    for row in rows:
        raw = (path / row['path']).read_bytes()
        if len(raw) != row['size'] or hashlib.sha256(raw).hexdigest() != row['sha256']:
            raise ValueError('主包文件校验失败：' + row['path'])
    return path, manifest


def list_installed(base):
    """List installed valid main packages in packages/ without modifying state."""
    base = Path(base).resolve()
    packages = base / 'packages'
    if not packages.is_dir():
        return []
    items = []
    for entry in sorted(packages.iterdir()):
        if not entry.is_dir() or entry.name.startswith('.'):
            continue
        mpath = entry / 'main-manifest.json'
        if not mpath.is_file():
            continue
        try:
            manifest = read(mpath)
            validate_manifest(manifest, base)
            items.append({
                'identity': entry.name,
                'label': describe_manifest(manifest),
                'format': manifest.get('format'),
                'project': manifest.get('project') or ('bh3-2017' if manifest.get('format') == 'BH2017-main' else ''),
                'version': manifest.get('version'),
            })
        except Exception:
            continue
    return items


def select_package(base, identity):
    base = Path(base).resolve()
    verify_installed(base, identity)
    previous = read(state_path(base)) if state_path(base).is_file() else {}
    if previous.get('current') != identity:
        write(state_path(base), dict(current=identity, previous=previous.get('current')))
    return identity


def import_main(base, archive):
    base = Path(base).resolve()
    packages = base / 'packages'
    packages.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as source:
        infos = source.infolist()
        if len(infos) > 10001 or len({i.filename.casefold() for i in infos}) != len(infos):
            raise ValueError('主包包含重复文件或文件过多')
        info = source.getinfo('main-manifest.json')
        if info.file_size > 4 * 1024 * 1024:
            raise ValueError('主包清单过大')
        manifest_raw = source.read(info)
        manifest = json.loads(manifest_raw)
        rows = validate_manifest(manifest, base)
        if {i.filename for i in infos} != {'main-manifest.json'} | {r['path'] for r in rows}:
            raise ValueError('主包内容与清单不一致')
        identity = compute_identity(manifest, manifest_raw)
        target = package_dir(base, identity)
        with tempfile.TemporaryDirectory(prefix='.import-', dir=packages) as temporary:
            # Publish from a unique directory. A previous interrupted import
            # must never reserve a fixed staging name for this identity.
            stage = Path(temporary) / 'payload'
            stage.mkdir()
            for row in rows:
                info = source.getinfo(row['path'])
                if info.file_size != row['size'] or (info.external_attr >> 16) & 0o170000 == 0o120000:
                    raise ValueError('主包大小不一致或包含符号链接')
                raw = source.read(info)
                if hashlib.sha256(raw).hexdigest() != row['sha256']:
                    raise ValueError('主包文件校验失败：' + row['path'])
                path = stage / row['path']
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
            (stage / 'main-manifest.json').write_bytes(manifest_raw)
            if target.exists():
                verify_installed(base, identity)
            else:
                os.replace(stage, target)
    previous = read(state_path(base)) if state_path(base).is_file() else {}
    if previous.get('current') != identity:
        write(state_path(base), dict(current=identity, previous=previous.get('current')))
    return identity


def rollback(base):
    state = read(state_path(base))
    previous = state.get('previous')
    if not previous:
        raise ValueError('没有可恢复的上一版主包')
    verify_installed(base, previous)
    write(state_path(base), dict(current=previous, previous=state['current']))


# Only the published main with this manifest needs the Windows copy adapter.
B24_LONG_PATH_MAIN = 'bh3-2018-0.2.0-abi1-0cc025a98ec2e95a1555699d4007027604c5dde1f5da72f6bb5a11453f072dbf'


def extended_path(path):
    import ntpath
    value = ntpath.normpath(os.fspath(path))
    if value.startswith(('\\\\?\\', '\\\\.\\')):
        return value
    if value.startswith('\\\\'):
        return '\\\\?\\UNC\\' + value[2:]
    drive, rest = ntpath.splitdrive(value)
    if not drive or not rest.startswith('\\'):
        raise ValueError('构建缓存需要绝对路径')
    return '\\\\?\\' + value


class WindowsBuildFiles:
    """Module-local adapter. Never change shutil globally or pass prefixes to Java."""
    def __getattr__(self, name):
        import shutil
        return getattr(shutil, name)

    def copytree(self, src, dst, **options):
        import shutil
        shutil.copytree(extended_path(src), extended_path(dst), **options)
        return dst


def launch_b24(entry, base):
    import runpy
    # Keep the original entry and CLI contract; scope the compatibility fix to
    # this child process and the verified package's build module.
    sys.path.insert(0, str(entry.parent / 'src'))
    from packager24 import build as module
    module.shutil = WindowsBuildFiles()
    sys.argv = [str(entry), str(base)]
    runpy.run_path(str(entry), run_name='__main__')


def build_launch_command(base, identity):
    path, manifest = verify_installed(base, identity)
    env = os.environ.copy()
    for key in ('PYTHONHOME', 'PYTHONPATH', 'VIRTUAL_ENV', 'TCL_LIBRARY', 'TK_LIBRARY'):
        env.pop(key, None)
    env.update(PYTHONNOUSERSITE='1', PYTHONUTF8='1')
    pythonw = base / 'tools/python/pythonw.exe'
    cmd = [str(pythonw), '-B', '-s', str(path / 'app/launch_gui.py'), str(base)]
    if os.name == 'nt' and identity == B24_LONG_PATH_MAIN:
        cmd[3:3] = [str(base / 'builder_host.py'), '--b24-long-paths']
    return cmd, path / 'app', env, manifest


def main():
    import threading
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    base = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
    lock_path = base / 'user-data/host.lock'
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    lock = lock_path.open('a+b')
    lock.seek(0)
    if os.name == 'nt':
        import msvcrt
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            messagebox.showinfo('构建器已打开', '请使用已经打开的构建器窗口。')
            return
    root = tk.Tk()
    root.title('BH-LOCRENASCI · 通用离线构建器 ' + read(base / 'base-manifest.json').get('base_version', ''))
    root.geometry('700x360')
    status = tk.StringVar()
    selected_var = tk.StringVar()
    installed_map = {}
    busy = [False]

    ttk.Label(root, text='BH-LOCRENASCI 通用离线构建器', font=('Microsoft YaHei UI', 18)).pack(pady=14)
    ttk.Label(root, textvariable=status, justify='center').pack(pady=6)
    ttk.Label(root, text='从各版本子仓库下载构建主包 ZIP 并导入；支持在同一工具链底座下切换多个版本。').pack(pady=6)

    picker_frame = ttk.Frame(root)
    picker_frame.pack(pady=8)
    ttk.Label(picker_frame, text='已导入主包：').pack(side='left', padx=4)
    combo = ttk.Combobox(picker_frame, textvariable=selected_var, state='readonly', width=44)
    combo.pack(side='left', padx=4)

    controls = ttk.Frame(root)
    controls.pack(pady=14)
    buttons = []

    def refresh():
        installed_map.clear()
        items = list_installed(base)
        labels = []
        for item in items:
            lbl = f"{item['label']}  [{item['identity'][-8:]}]"
            installed_map[lbl] = item['identity']
            labels.append(lbl)
        combo['values'] = labels
        state = read(state_path(base)) if state_path(base).is_file() else {}
        current = state.get('current')
        if current:
            _, manifest = verify_installed(base, current)
            mode_tag = ' · 预编译宿主' if manifest.get('host_mode') == 'prebuilt' else ''
            desc = describe_manifest(manifest) + ' · ' + ' / '.join(
                'A32' if abi == ARM32 else 'X86' for abi in manifest.get('supported_abis', [ARM32])) + mode_tag
            for lbl, ident in installed_map.items():
                if ident == current:
                    selected_var.set(lbl)
                    break
        else:
            desc = '尚未导入'
            selected_var.set('')
        status.set('当前构建主包：' + desc + '\n基础包工具链：' + read(base / 'base-manifest.json')['toolchain_id'])

    def task(action):
        busy[0] = True
        for button in buttons:
            button.configure(state='disabled')
        combo.configure(state='disabled')
        status.set('正在校验或运行，请稍候……')

        def worker():
            error = None
            try:
                action()
            except Exception as exc:
                error = str(exc)

            def finish():
                busy[0] = False
                for button in buttons:
                    button.configure(state='normal')
                combo.configure(state='readonly')
                try:
                    refresh()
                except Exception as exc:
                    status.set(str(exc))
                if error:
                    messagebox.showerror('操作未完成', error, parent=root)

            root.after(0, finish)

        threading.Thread(target=worker, daemon=True).start()

    def on_select(_event=None):
        lbl = selected_var.get()
        ident = installed_map.get(lbl)
        if ident:
            task(lambda: select_package(base, ident))

    combo.bind('<<ComboboxSelected>>', on_select)

    def choose():
        path = filedialog.askopenfilename(title='导入构建主包', filetypes=[('构建主包', '*.zip')])
        if path:
            task(lambda: import_main(base, path))

    def launch():
        state = read(state_path(base)) if state_path(base).is_file() else {}
        if not state.get('current'):
            messagebox.showinfo('导入主包', '请先导入构建主包。', parent=root)
            return

        def run():
            cmd, cwd, env, _ = build_launch_command(base, state['current'])
            result = subprocess.run(cmd, cwd=cwd, env=env)
            if result.returncode:
                raise ValueError('构建界面退出异常，请查看 user-data/logs 中的日志。')

        task(run)

    for title, command in [
        ('导入构建主包', choose),
        ('打开构建界面', launch),
        ('恢复上一版', lambda: task(lambda: rollback(base))),
    ]:
        button = ttk.Button(controls, text=title, command=command)
        button.pack(side='left', padx=7)
        buttons.append(button)

    root.protocol('WM_DELETE_WINDOW', lambda: root.destroy() if not busy[0] else messagebox.showinfo(
        '正在运行', '请先关闭构建界面或等待导入完成。', parent=root))
    try:
        refresh()
    except Exception as exc:
        status.set(str(exc))
    root.mainloop()


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--b24-long-paths':
        launch_b24(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        main()

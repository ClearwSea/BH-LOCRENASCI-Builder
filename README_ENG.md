<div align="center">
  <img src="docs/assets/logo.png" alt="BH-LOCRENASCI-Builder Logo" width="164"><br>
  <h1>BH-LOCRENASCI-Builder</h1>
  <p>Universal Windows x64 offline builder base for BH-TIMEMACHINE Honkai Impact 3rd offline edition sub-repositories.</p>

[简体中文](README.md) | English

  <p>
    <img src="https://img.shields.io/badge/platform-Windows%20x64-007ec6" alt="Platform">
    <img src="https://img.shields.io/badge/runtime-Python-3776ab" alt="Runtime">
    <a href="https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest"><img src="https://img.shields.io/github/v/release/ClearwSea/BH-LOCRENASCI-Builder" alt="Latest Release"></a>
    <a href="https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest"><img src="https://img.shields.io/github/downloads/ClearwSea/BH-LOCRENASCI-Builder/total" alt="Total Downloads"></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/ClearwSea/BH-LOCRENASCI-Builder" alt="License"></a>
  </p>

  <p>
    <a href="https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest">🧱 Download Universal Base</a> ·
    <a href="#download-and-build">🚀 Download and build</a> ·
    <a href="#design-principles">🧭 Design</a> ·
    <a href="#repository-structure">📂 Structure</a> ·
    <a href="#open-source-scope--third-party-tools">⚖️ Third-Party Licenses</a> ·
    <a href="docs/agent-guide.en.md">🤖 Agent Guide</a>
  </p>

  <table>
    <tr><th colspan="4" align="center">BH-TIMEMACHINE</th></tr>
    <tr><td colspan="4" align="center"><b>Universal Builder</b>: <a href="https://github.com/ClearwSea/BH-LOCRENASCI-Builder"><b>BH-LOCRENASCI-Builder</b></a></td></tr>
    <tr><th align="center">2016</th><th align="center">2017</th><th align="center">2018</th><th align="center">2019</th></tr>
    <tr>
      <td align="center">BH2016-V10</td>
      <td align="center">BH2017-V16<br><a href="https://github.com/ClearwSea/BH2017-LOCRENASCI-B19">BH2017-V19</a></td>
      <td align="center"><a href="https://github.com/ClearwSea/BH2018-LOCRENASCI-B24">BH2018-V24</a><br>BH2018-V25</td>
      <td align="center"><a href="https://github.com/ClearwSea/BH2019-LOCRENASCI-B29">BH2019-V29</a><br>BH2019-V33</td>
    </tr>
  </table>
</div>

---

## New here? Ask an agent to help

Send this repository link to an agent that can operate your computer and paste this request.

> Read the Agent Guide. Find out what I want to play, check my device before downloading, and reuse the files I have. Help me build and install the game. If I need to obtain a file myself, tell me which one, why and where to look.

[Agent Guide](docs/agent-guide.en.md) · [简体中文](docs/agent-guide.md)

## Build it yourself

1. Pick a game release below (only public repositories with published releases are linked; others are placeholders). Check the game README for original inputs before downloading.

   BH2016-V10 · BH2017-V16 · [BH2017-V19](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/releases/latest) · [BH2018-V24](https://github.com/ClearwSea/BH2018-LOCRENASCI-B24/releases/latest) · BH2018-V25 · [BH2019-V29](https://github.com/ClearwSea/BH2019-LOCRENASCI-B29/releases/latest) · BH2019-V33

2. Get the main and supplemental ZIPs from the selected release. Their versions may differ. Check the required Base and verify each download with its release’s `SHA256SUMS.txt`.
3. Reuse a compatible Base or extract the [Windows x64 Base](https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest). Main packages using **prebuilt** hosts (such as `B19-V0.5.2+`) work from normal directories; for source-compiled host packages (such as legacy `B19-V0.5.0` or `B24`), extract to a short ASCII path such as `C:\B\构建器.exe`. Import the main ZIP via **导入构建主包**. Select the supplement and original inputs in the build window.
4. Choose A32 for a phone running 32-bit ARM apps or X86 for a compatible 32-bit x86 emulator. **全部构建** builds both. Install the matching APK and import its companion ZIP from the same run in the launcher.

## Design Principles

- **Download once, share across versions**: Provides `构建器.exe`, `builder_host.py`, the dual-ABI (`armeabi-v7a` / `x86`) offline Windows x64 toolchain (CPython, Temurin OpenJDK 17, Gradle 8.9, Android API 35 & Build Tools, Chaquopy, Zig, FFmpeg, vgmstream, UnityPy), and `user-data/` management.
- **Prebuilt hosts & backward compatibility**: Supports `host_mode: "prebuilt"` (shows a prebuilt-host badge and skips player-side Gradle and `x86` wheelhouse checks); defaults to `source` mode when omitted and remains compatible with legacy `1.0.0` ARM main packages.
- **Multi-version main package switching**: Supports importing and switching `BH2017-main` and `BH-LOCRENASCI-main` packages from multiple version sub-repositories in place, with one-click rollback.

## Repository Structure

- `src/builder_host.py`: Main package verification, import, multi-version switching, rollback, and launch host.
- `src/DesktopLauncher.cs`: Lightweight Windows `构建器.exe` launcher source.
- `src/distribution.py`: Base ZIP and Main ZIP distribution packaging utilities (including `--host-mode`).
- `src/bh-x86.gradle`, `src/x86-dependencies.json`: Dual-ABI `x86` offline dependency configuration and lock manifest.
- `docs/main-package-contract.md`: Sub-repository main package integration contract.
- `docs/agent-guide.md` / `docs/agent-guide.en.md`: Universal Agent guide for building and playing.
- `tests/`: Compatibility, dual-ABI, long-path, engineering-notice, and prebuilt-host tests (`test_builder_host.py`, `test_dual_base.py`, `test_windows_paths.py`, `test_engineering_notice.py`, `test_v112_prebuilt.py`).

## Open-Source Scope & Third-Party Tools

- **Repository Scope (MIT License)**: This Git repository contains only project-owned host, launcher, packaging scripts, and docs under [LICENSE](LICENSE). It contains **no** third-party tool binaries, game clients, or game assets.
- **Third-Party Tools in Release Base ZIP**: `BH-LOCRENASCI-Builder-Base-Windows-x64.zip` bundles independent third-party tools (CPython 3.13.15/3.11, Temurin OpenJDK 17.0.20.1+1, Gradle 8.9, Android API 35 & Build Tools 34/35, Chaquopy 17.2.0, Zig 0.15.2, FFmpeg 9.0.2, vgmstream 7c520e8f, UnityPy 1.25.4). Each remains under its own upstream license and is **not** relicensed under MIT. Complete license texts and source archives are included inside the ZIP (`LICENSES/`, `THIRD-PARTY.md`, `THIRD-PARTY-INVENTORY.json`, `SOURCE-ARCHIVES.json`, `third-party-sources/`). See [NOTICE.md](NOTICE.md).

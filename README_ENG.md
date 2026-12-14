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
      <td align="center"><a href="https://github.com/ClearwSea/BH2016-LOCRENASCI-B10">BH2016-V10</a></td>
      <td align="center"><a href="https://github.com/ClearwSea/BH2017-LOCRENASCI-B16">BH2017-V16</a><br><a href="https://github.com/ClearwSea/BH2017-LOCRENASCI-B19">BH2017-V19</a></td>
      <td align="center"><a href="https://github.com/ClearwSea/BH2018-LOCRENASCI-B24">BH2018-V24</a><br><a href="https://github.com/ClearwSea/BH2018-LOCRENASCI-B25">BH2018-V25</a></td>
      <td align="center"><a href="https://github.com/ClearwSea/BH2019-LOCRENASCI-B29">BH2019-V29</a><br><a href="https://github.com/ClearwSea/BH2019-LOCRENASCI-B33">BH2019-V33</a></td>
    </tr>
  </table>
</div>

---

> [!NOTE]
> **AI / LLM / Agent Entry**: Read the [Universal Agent Guide (English)](docs/agent-guide.en.md) ([简体中文](docs/agent-guide.md)) first. Always confirm with the user which version (e.g., 2017-V1.9 / 2018-V2.4) they want to play and which files they already have before starting.

## Download and build

1. Choose the latest release for [B19 CN 1.9](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/releases/latest) or [B24 SEA 2.4](https://github.com/ClearwSea/BH2018-LOCRENASCI-B24/releases/latest). Check the required builder, download the main and supplemental ZIPs and verify them against `SHA256SUMS.txt`. Their version numbers may differ.
2. Extract the [latest Windows x64 base](https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest) or reuse a compatible installation. Run `构建器.exe`, import the main ZIP and open the build screen. Select the supplement there.
3. Choose A32 for phones, X86 for emulators that run 32-bit x86 apps, or **全部构建** for two APKs with one shared resource ZIP. See the [installation guide](docs/agent-guide.en.md).

## Design Principles

- **Download once, share across versions**: Provides `构建器.exe`, `builder_host.py`, the offline Windows x64 toolchain (CPython, Temurin OpenJDK 17, Gradle 8.9, Android API 35 & Build Tools, Chaquopy, Zig, FFmpeg, vgmstream, UnityPy), and `user-data/` management.
- **Multi-version main package switching**: Supports importing and switching `BH-LOCRENASCI-main` packages from multiple version sub-repositories in place, with one-click rollback.

## Repository Structure

- `src/builder_host.py`: Main package verification, import, multi-version switching, rollback, and launch host.
- `src/DesktopLauncher.cs`: Lightweight Windows `构建器.exe` launcher source.
- `src/distribution.py`: Base ZIP and Main ZIP distribution packaging utilities.
- `docs/main-package-contract.md`: Sub-repository main package integration contract.
- `docs/agent-guide.md` / `docs/agent-guide.en.md`: Universal Agent guide for building and playing.
- `tests/test_builder_host.py`: Compatibility and security unit tests.

## Open-Source Scope & Third-Party Tools

- **Repository Scope (MIT License)**: This Git repository contains only project-owned host, launcher, packaging scripts, and docs under [LICENSE](LICENSE). It contains **no** third-party tool binaries, game clients, or game assets.
- **Third-Party Tools in Release Base ZIP**: `BH-LOCRENASCI-Builder-Base-Windows-x64.zip` bundles independent third-party tools (CPython 3.13.15/3.11, Temurin OpenJDK 17.0.20.1+1, Gradle 8.9, Android API 35 & Build Tools 34/35, Chaquopy 17.2.0, Zig 0.15.2, FFmpeg 9.0.2, vgmstream 7c520e8f, UnityPy 1.25.4). Each remains under its own upstream license and is **not** relicensed under MIT. Complete license texts and source archives are included inside the ZIP (`LICENSES/`, `THIRD-PARTY.md`, `THIRD-PARTY-INVENTORY.json`, `SOURCE-ARCHIVES.json`, `third-party-sources/`). See [NOTICE.md](NOTICE.md).

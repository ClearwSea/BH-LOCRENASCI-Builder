<div align="center">
  <img src="docs/assets/logo.png" alt="BH-LOCRENASCI-Builder Logo" width="164"><br>
  <h1>BH-LOCRENASCI-Builder</h1>
  <p>通用离线构建器底座（独立总仓），用于承载多个崩坏3离线版本子仓库的构建主包。</p>

简体中文 | [English](README_ENG.md)

  <p>
    <img src="https://img.shields.io/badge/platform-Windows%20x64-007ec6" alt="Platform">
    <img src="https://img.shields.io/badge/runtime-Python-3776ab" alt="Runtime">
    <a href="https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest"><img src="https://img.shields.io/github/v/release/ClearwSea/BH-LOCRENASCI-Builder" alt="Latest Release"></a>
    <a href="https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest"><img src="https://img.shields.io/github/downloads/ClearwSea/BH-LOCRENASCI-Builder/total" alt="Total Downloads"></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/ClearwSea/BH-LOCRENASCI-Builder" alt="License"></a>
  </p>

  <p>
    <a href="https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest">🧱 下载通用底座</a> ·
    <a href="#下载与构建">🚀 下载与构建</a> ·
    <a href="#设计原则">🧭 设计原则</a> ·
    <a href="#目录结构">📂 目录结构</a> ·
    <a href="#开源范围与第三方工具说明">⚖️ 第三方工具与许可</a> ·
    <a href="docs/main-package-contract.md">📖 主包接入契约</a> ·
    <a href="docs/agent-guide.md">🤖 Agent 协作指南</a>
  </p>

  <table>
    <tr>
      <th colspan="4" align="center">BH-TIMEMACHINE</th>
    </tr>
    <tr>
      <td colspan="4" align="center">
        <b>通用打包器</b>：<a href="https://github.com/ClearwSea/BH-LOCRENASCI-Builder"><b>BH-LOCRENASCI-Builder</b></a>
      </td>
    </tr>
    <tr>
      <th align="center">2016</th>
      <th align="center">2017</th>
      <th align="center">2018</th>
      <th align="center">2019</th>
    </tr>
    <tr>
      <td align="center">BH2016-V10</td>
      <td align="center">BH2017-V16<br><a href="https://github.com/ClearwSea/BH2017-LOCRENASCI-B19">BH2017-V19</a></td>
      <td align="center"><a href="https://github.com/ClearwSea/BH2018-LOCRENASCI-B24">BH2018-V24</a><br>BH2018-V25</td>
      <td align="center"><a href="https://github.com/ClearwSea/BH2019-LOCRENASCI-B29">BH2019-V29</a><br>BH2019-V33</td>
    </tr>
  </table>
</div>

---

## 第一次玩？可以让 Agent 协助安装

把本仓库链接和下面这段话一起发给能操作电脑的 Agent。

> 请阅读 Agent 使用指南，先弄清我想玩哪个版本，下载前检查设备是否适合，尽量复用已有文件。帮我构建并安装游戏。如果需要我自己找文件，请告诉我要找哪个、为什么需要、去哪里找。

[中文 Agent 使用指南](docs/agent-guide.md) · [English](docs/agent-guide.en.md)

## 自己下载与构建

1. 从下方选择游戏发布页（仅已公开并发布 Release 的版本提供链接；其余为占位）。先看对应子仓 README，确认能备齐原始材料。

   BH2016-V10 · BH2017-V16 · [BH2017-V19](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/releases/latest) · [BH2018-V24](https://github.com/ClearwSea/BH2018-LOCRENASCI-B24/releases/latest) · BH2018-V25 · [BH2019-V29](https://github.com/ClearwSea/BH2019-LOCRENASCI-B29/releases/latest) · BH2019-V33

2. 在所选发布页下载构建主包和补充包，两者版本号可以不同。核对底座要求，并用各自发布页的 `SHA256SUMS.txt` 校验下载文件。
3. 复用兼容底座，或解压 [Windows x64 底座](https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest)。使用**预编译宿主**的主包（如 `B19-V0.5.2` 及以上）可直接放常规目录；仍使用源码编译宿主的主包（如旧版 `B19-V0.5.0`、`B24`），请将启动程序解压至纯英文短路径 `C:\B\构建器.exe`。点击「导入构建主包」选择主包 ZIP，再到构建界面选择补充包和原始材料。
4. 能运行 32 位 ARM 应用的手机选 A32，支持 32 位 x86 应用的模拟器选 X86。「全部构建」可同时生成两种 APK。安装对应 APK 后，在启动页导入同次生成的配套资源 ZIP。

## 设计原则

- **一次下载底座，多版本共用**：总仓提供 `构建器.exe`、`builder_host.py`、双架构（`armeabi-v7a` / `x86`）离线工具链（Python / JDK / Android SDK / Gradle / Chaquopy / FFmpeg / vgmstream / Zig）及 `user-data/` 管理。
- **预编译宿主与向后兼容**：支持 `host_mode: "prebuilt"`（窗口显示「预编译宿主」标识，跳过玩家侧 Gradle 与 `x86` wheelhouse 校验）；未声明时默认维持 `source` 模式，并兼容旧版 `1.0.0` ARM 主包。
- **多版本主包切换**：支持 `BH2017-main` 与 `BH-LOCRENASCI-main` 主包格式，在同一底座目录导入并切换不同版本子仓库的构建主包，并保留一键「恢复上一版」。

## 目录结构

- `src/builder_host.py`：主包校验、导入、多版本切换、回退与启动入口。
- `src/DesktopLauncher.cs`：Windows `构建器.exe` 轻量启动器源码。
- `src/distribution.py`：基础包（Base ZIP）与各版本主包（Main ZIP）分发打包工具（含 `--host-mode`）。
- `src/bh-x86.gradle`、`src/x86-dependencies.json`：双架构构建的 `x86` 离线依赖配置与锁定清单。
- `docs/main-package-contract.md`：子仓库构建主包接入契约。
- `docs/agent-guide.md`、`docs/agent-guide.en.md`：通用 Agent 构建与游玩指南。
- `tests/`：底座兼容性、双架构、长路径、工程模式提示与预编译宿主测试（`test_builder_host.py`、`test_dual_base.py`、`test_windows_paths.py`、`test_engineering_notice.py`、`test_v112_prebuilt.py`）。

## 开源范围与第三方工具说明

- **本仓库开源范围（MIT 许可证）**：本 Git 仓库仅包含项目自有的底座宿主、启动器、分发打包脚本与文档，版权归属见 [LICENSE](LICENSE)。本仓库**不包含**任何第三方预编译工具二进制、游戏客户端或游戏素材。
- **离线底座包中的第三方工具**：GitHub Releases 发布的 Windows 通用底座压缩包（BH-LOCRENASCI-Builder-Base-Windows-x64.zip）附带以下独立第三方工具链。各组件均保留原始版权并依各自上游许可证分发，**不适用本仓库 MIT 许可证**；底座包内已完整随附 LICENSES/、THIRD-PARTY.md、THIRD-PARTY-INVENTORY.json、SOURCE-ARCHIVES.json 及 `third-party-sources/` 对应源码归档：

| 第三方组件 | 许可与随附说明 |
| --- | --- |
| CPython 3.13.15 / 3.11 | PSF 及内含组件许可（见底座内 LICENSES/CPython-*） |
| Temurin OpenJDK 17.0.20.1+1 | GPL-2.0 with Classpath Exception（随附 JDK 源码与构建脚本） |
| Gradle 8.9 及缓存 Java 构件 | Apache-2.0 / MIT / BSD / EPL / CDDL 等（源码 JAR 位于 `third-party-sources/maven`） |
| Android API 35 与 Build Tools 34/35 | AOSP 及 Android SDK 条款，不含 Google Play 服务或专有附加组件；API 35 存根源码随附 |
| Chaquopy 17.2.0 及 Android Python 运行库 | MIT / PSF / BSD / LLVM；libgfortran 为 GPL-3.0 with GCC Runtime Exception（对应源码随附） |
| Zig 0.15.2 | MIT（含 LLVM / libc 等上游许可文件） |
| FFmpeg 9.0.2 | LGPL-2.1-or-later（未启用 GPL / nonfree，随附官方源码归档） |
| vgmstream 7c520e8f | ISC 主体，依赖含 LGPL / BSD 类许可（随附对应源码与依赖源码） |
| UnityPy 1.25.4 及桌面 Python 依赖 | 保留各自上游许可；UnityPy 补丁见底座内 patches/，不含 FMOD 运行库 |

更多许可边界与免责说明见 [NOTICE.md](NOTICE.md)。

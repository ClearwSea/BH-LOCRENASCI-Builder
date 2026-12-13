# Agent Guide: Building and Playing (BH-TIMEMACHINE Universal)

**For players and assistants.** Use this guide for version selection, download checks, installation and play. For changes to a game project, use its own development instructions. [B19 quick reference](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/blob/main/docs/agent-guide.en.md) · [B19 development](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/blob/main/AGENTS.md)

This guide is for AI / LLM / Agents helping users download, build, install, and play **BH-TIMEMACHINE** offline editions. All version repositories share the universal Windows x64 offline builder base (`BH-LOCRENASCI-Builder`) and import the target version main package.

## 0. First Step: Confirm Version and Goal with the User (Mandatory)

Never assume the user already knows which repositories or versions exist in this series. Before downloading or giving instructions, **explicitly list available versions and confirm these three points**:

1. **Which version do they want to play?**
   - **2017 Edition (CN V1.9)**: [BH2017-LOCRENASCI-B19](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19) (`BH2017-LOCRENASCI-B19-Builder-Main-v*.zip`)
   - **2018 Edition (SEA V2.4 + CN Trial 2.4)**: [BH2018-LOCRENASCI-B24](https://github.com/ClearwSea/BH2018-LOCRENASCI-B24) (`BH2018-LOCRENASCI-B24-Builder-Main-v*.zip`)
   - **Universal Offline Builder Base**: [BH-LOCRENASCI-Builder](https://github.com/ClearwSea/BH-LOCRENASCI-Builder) (shared Windows x64 toolchain base; **not a playable Android APK**)
2. **What is their goal?** Building & playing on Android, or reading/modifying source code? (If they just want to play, go straight to building.)
3. **Which files do they already have?** Source repos, the Windows builder base ZIP, main package ZIPs, and supplemental ZIPs **cannot** be installed directly as Android APKs, and original game clients / 7.x resources are not hosted here.

## 1. Check GitHub Connectivity First

Before downloading large Release assets (base ZIP ~1.1 GiB, supplements hundreds of MiB), run a bounded connectivity probe (~10s connect timeout, ~20s total, reading 1–4 MiB via Range). If timeouts repeat or speed stays below ~200 KiB/s, **explicitly tell the user that GitHub connectivity is poor**, share observed metrics, and suggest practical alternatives. Never send credentials, signing keys, or saves to third-party relays, and verify downloads against `SHA256SUMS.txt`.

## 2. Environment & Device Checks

- **PC**: Use the published Windows x64 builder base. Do not rewrite Windows paths for Linux/macOS and claim they work. Reserve **20 GiB** extra free disk space (**30+ GiB** for multiple builds).
- **Android device**: Built APKs and embedded Python runtime target **ARM32**. The device needs native ARM32 support or a working system translation layer; TANGO is not provided, and untested devices/emulators are not guaranteed.
- **Install mode**: Overwrite updates require exporting the save from the launcher first and keeping the original signing key.

## 3. Required Inputs by Version

Download `BH-LOCRENASCI-Builder-Base-Windows-x64.zip` from [BH-LOCRENASCI-Builder Releases](https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases), then prepare inputs for the chosen version:

| Version | Main & Supplemental Packages (Version Releases) | User-Provided Original Inputs | Build Outputs |
| --- | --- | --- | --- |
| **2017 (V1.9)** | `BH2017-LOCRENASCI-B19-Builder-Main-v*.zip` + `BH2017-LOCRENASCI-B19-Supplements-v*.zip` | CN 1.9 APK, CN 2.4 reference APK, 7.x PC Windows `StreamingAssets` (containing `Audio/` & `Video/`) | `崩坏3·2017 独立版.apk` + `client-videos.zip` |
| **2018 (V2.4)** | `BH2018-LOCRENASCI-B24-Builder-Main-v*.zip` + `BH2018-LOCRENASCI-B24-Supplements-v*.zip` | SEA 2.4 XAPK, CN Trial 2.4 APK, 7.x PC Windows `StreamingAssets` (containing `Audio/` & `Video/`) | `崩坏3·2018 独立版.apk` + `client-videos-24.zip` |

If the user does not know where to find clients or 7.x resources, share the third-party reference video IDs from the target repo README (1.9 APK: `BV1UU4u6yE8R`; 2.4 reference: `BV1zJ411N7Qz`; 7.x PC assets: `BV1xCpPezEeM`), explicitly noting these are **reference videos—not files to download directly**. Never fabricate download links.

## 4. Base Setup, Switching & Phone Install

1. Extract `BH-LOCRENASCI-Builder-Base-Windows-x64.zip` to a short path (e.g., `C:\BH3Builder`; root `BH-LOCRENASCI-Builder/`). When migrating from legacy V0.1.7, copy the entire `user-data/` (especially `user-data/keys`) into the new base root first.
2. Run `构建器.exe` -> **Import Main Package** -> select the target version main package ZIP. Multiple versions can be switched in place with one-click rollback. Never bypass checksum or toolchain checks.
3. Transfer the built APK and **same-build video ZIP** (`client-videos.zip` for 2017, `client-videos-24.zip` for 2018) to the phone. Before overwriting an existing install, export the save outside the app directory and keep the original signing key.
4. In the launcher, pick the **same-build video ZIP** (never the builder/main/supplemental ZIP; do not unzip it), import or create a save in the built-in Save Editor, and log in offline with any credentials or guest mode.
5. In final delivery, report the version, APK/video paths and SHA-256 hashes, signing key backup location, verified vs. pending checks, and concise next steps.

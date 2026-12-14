# Agent Guide: Building and Playing (BH-TIMEMACHINE Universal)

**For players and assistants.** Use this guide for version selection, download checks, installation and play. For changes to a game project, use its own development instructions. [B19 quick reference](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/blob/main/docs/agent-guide.en.md) · [B19 development](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/blob/main/AGENTS.md)

This guide is for AI / LLM / Agents helping users download, build, install, and play **BH-TIMEMACHINE** offline editions. All version repositories share the universal Windows x64 offline builder base (`BH-LOCRENASCI-Builder`) and import the target version main package.

## 0. First Step: Confirm Version and Goal with the User (Mandatory)

Never assume the user already knows which repositories or versions exist in this series. Before downloading or giving instructions, **explicitly list available versions and confirm these three points**:

1. **Which version do they want to play?**
   - **B19 (CN 1.9)** — [latest release and downloads](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/releases/latest)
   - **B24 (SEA 2.4 and CN Trial 2.4)** — [latest release and downloads](https://github.com/ClearwSea/BH2018-LOCRENASCI-B24/releases/latest)
   - **Universal Windows x64 builder** — [latest base](https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest) for both projects.
2. **What is their goal?** Building & playing on Android, or reading/modifying source code? (If they just want to play, go straight to building.)
3. **Which files do they already have?** Source repos, the Windows builder base ZIP, main package ZIPs, and supplemental ZIPs **cannot** be installed directly as Android APKs, and original game clients / 7.x resources are not hosted here.

## 1. Check GitHub Connectivity First

Before downloading large Release assets (base ZIP ~1.1 GiB, supplements hundreds of MiB), run a bounded connectivity probe (~10s connect timeout, ~20s total, reading 1–4 MiB via Range). If timeouts repeat or speed stays below ~200 KiB/s, **explicitly tell the user that GitHub connectivity is poor**, share observed metrics, and suggest practical alternatives. Never send credentials, signing keys, or saves to third-party relays, and verify downloads against `SHA256SUMS.txt`.

## 2. Environment & Device Checks

- **PC**: Use the published Windows x64 builder base. Do not rewrite Windows paths for Linux/macOS and claim they work. Reserve **20 GiB** extra free disk space (**30+ GiB** for multiple builds).
- **Android device** — Choose A32 for phones with 32-bit ARM support or working system translation. X86 requires an emulator that runs 32-bit x86 apps. For experimental B24 X86 support, LDPlayer 9 on Android 9 is recommended. The project does not supply TANGO.
- **Install mode**: Overwrite updates require exporting the save from the launcher first and keeping the original signing key.

## 3. Required Inputs by Version

Check the selected game release for the minimum base requirement. Reuse a compatible base or get `BH-LOCRENASCI-Builder-Base-Windows-x64.zip` from the [latest builder release](https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest). Download both game ZIPs from the selected release. Their version numbers may differ. Check each file against its release’s `SHA256SUMS.txt`. Reuse a matching supplement.

| Version | Main & Supplemental Packages (Version Releases) | User-Provided Original Inputs | Build Outputs |
| --- | --- | --- | --- |
| [B19 CN 1.9](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/releases/latest) | `B19-Builder-Main-*.zip` and the listed `Supplements` ZIP | CN 1.9 APK, CN Trial 2.4 APK, 7.x PC `StreamingAssets` containing `Audio/` and `Video/` | Target APK and `client-videos.zip` |
| [B24 SEA 2.4](https://github.com/ClearwSea/BH2018-LOCRENASCI-B24/releases/latest) | `B24-Builder-Main-*.zip` and the listed `Supplements` ZIP | SEA 2.4 XAPK, CN Trial 2.4 APK, 7.x PC `StreamingAssets` containing `Video/` | Target APK and `client-videos-24.zip` |

If the user does not know where to find clients or 7.x resources, share the third-party reference video IDs from the target repo README (1.9 APK: `BV1UU4u6yE8R`; 2.4 reference: `BV1zJ411N7Qz`; 7.x PC assets: `BV1xCpPezEeM`), explicitly noting these are **reference videos—not files to download directly**. Never fabricate download links.

## 4. Base Setup, Switching & Phone Install

1. Extract `BH-LOCRENASCI-Builder-Base-Windows-x64.zip` to a short path (e.g., `C:\BH3Builder`; root `BH-LOCRENASCI-Builder/`). When replacing the base, back up and copy the entire `user-data/` (especially `user-data/keys`) into the new base root first.
2. In `构建器.exe`, import the main ZIP and open the build screen. Select the client files, PC assets, supplement and output location. Choose A32 or X86, or select **全部构建** for two APKs with a shared resource ZIP. Check both results in the build receipt. You can switch packages or roll back. Always verify checksums and toolchain compatibility.
3. Transfer the built APK and **same-build video ZIP** (`client-videos.zip` for 2017, `client-videos-24.zip` for 2018) to the phone or emulator. Before overwriting an existing install, export the save outside the app directory and keep the original signing key.
4. Check the launcher’s `[A32]` or `[X86]` label. Export your save before switching builds. Import the same-build resource ZIP without extracting it. Create or import a save and log in offline. For B24 phone verification on LDPlayer, confirm, deny the system phone permission and confirm the in-game prompt.
5. In final delivery, report the version, APK/video paths and SHA-256 hashes, signing key backup location, verified vs. pending checks, and concise next steps.

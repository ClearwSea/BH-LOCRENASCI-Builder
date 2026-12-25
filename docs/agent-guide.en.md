# Build and play with an agent

[简体中文](agent-guide.md) · [Project directory](../README_ENG.md)

## 00 · Start with the outcome

Use the capabilities and permissions available. With chat alone, guide one step at a time using screenshots. With web access, verify releases and sources. With computer access, inspect files and run the build. With device access, install and test if requested. Do not claim actions you cannot verify.

## 01 · Decide what the user needs

Use what they have told you. Ask only what changes the next step. If undecided, ask which era they remember and what device they have. An existing APK and matching ZIP can go straight to §10. For updates protect saves and keys first. For failures start at §11. For build-only requests stop after checking the outputs.

Match detail to the conversation. Give beginners one action, a direct source and the exact filename. Give regular users a checklist. Offer technical users hashes, toolchain identity, parameters and logs. Keep the same checks for everyone.

## 02 · Find a playable release

[B19 CN 1.9](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/releases/latest) · [B24 SEA 2.4](https://github.com/ClearwSea/BH2018-LOCRENASCI-B24/releases/latest) · [B29 JP 2.9 + Chinese resources](https://github.com/ClearwSea/BH2019-LOCRENASCI-B29/releases/latest)

Check the directory for newer projects. Confirm that the selected latest stable release has a main package, its required assets and a compatible Base. A repository alone does not confirm availability. If access fails, report what could not be verified.

## 03 · Check the device before large downloads

Read the selected project's tested devices, compatibility notes and release caveats. Match the exact model, OS and game branch. With permission check Android settings or ADB `getprop ro.product.cpu.abilist32`. Check storage, existing installation and, for connection problems, system proxy settings.

- **A32** needs 32-bit ARM execution. Native support on only some cores can limit performance. A working translation layer such as TANGO may help. The project does not supply it. A 64-bit label or an ABI list alone cannot prove compatibility.
- On recent Huawei devices check whether the actual system runs Android APKs. Check model-specific reports for Kirin and Dimensity devices. If APKs cannot run or no viable 32-bit environment exists, recommend a tested emulator first. For uncertain cases explain the risk before downloading.
- **X86** requires 32-bit x86 app support. Consult the game's emulator tests. B24 lists LDPlayer 9 on Android 9 as experimental. B29 requires Android 7.0 or later.

## 04 · Check the PC and existing files

Use Windows x64. Check write, extraction and execution permissions, a short writable output path, non-ASCII user and temporary paths, and free space. Budget 20 GiB beyond inputs and tools for a full run, 30 GiB or more for repeats, subject to the game README. Inspect supplied folders, Downloads, Desktop and the current workspace within scope. Identify files by contents and checksums before downloading again.

Example for a beginner: “Your phone supports A32. I found the Base and both ZIPs. I still need the [SEA 2.4 full client (APK)](https://honkai-impact-3.en.uptodown.com/android/download/91139047). Choose the 1.38 GB file for 2.4.0 and leave it intact. I can verify the other files meanwhile.”

## 05 · Test download access

From the actual download environment check GitHub pages, release assets and relevant third-party hosts separately. Request a 1–4 MiB range and cap the read even if Range is ignored. Allow about 10 seconds per probe and 20 seconds total. Report repeated timeouts, disconnects or sustained speeds below 200 KiB/s with the affected host and measured result. Offer resume, a browser or the user's existing proxy. Keep TLS verification on and never forward credentials, saves or keys to mirrors.

## 06 · Get the original inputs

[B19 CN 1.9](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19) · [B24 SEA 2.4](https://github.com/ClearwSea/BH2018-LOCRENASCI-B24) · [B29 JP 2.9 + Chinese resources](https://github.com/ClearwSea/BH2019-LOCRENASCI-B29)

The project distributes adaptation tools. Original game assets belong to their respective rights holders and are supplied locally. Follow the selected README for current sources, which may be archives, shared drives, distribution sites or video descriptions. Explain what each file supplies. Confirm the source and any login or download requirements with the user. Links may expire or files may differ. Avoid extra installers and check files before use. Never invent URLs.

| Game | Inputs in addition to main and supplement | ZIP for the device |
|---|---|---|
| B19 | CN 1.9 APK for the game, CN trial 2.4 APK for reference data, 7.x PC `StreamingAssets` directly containing `Audio/` and `Video/` | `client-videos.zip` |
| B24 | SEA 2.4 full client (APK with OBB), CN trial 2.4 reference APK, 7.x PC `StreamingAssets` containing `Video/` | `client-videos-24.zip` |
| B29 | JP 2.9 APK, intact `main.190.com.miHoYo.bh3rdJP.obb` for game data, CN 2.9 external `files` directory | `client-resources.zip` |

### Give the user a source for each missing input

**Check local files first. For each gap give a clickable page, what to select and the next step.** An extension alone leaves the user guessing. If a page is inaccessible, still provide its reference link, explain what remains unverified and ask for a redacted screenshot if needed. Third-party listings change. Check versions and skip ads and download assistants. Use video descriptions only.

- **B24 input 1 · SEA24** → [Uptodown historical build](https://honkai-impact-3.en.uptodown.com/android/download/91139047). Select Honkai Impact 3 (SEA) **2.4.0**, **1.38 GB**, package `com.miHoYo.bh3oversea`. Avoid the latest version. The page says APK and the filename may end in `.apk`. If the first field still says XAPK, it describes the internal structure. No separate .xapk download is needed. Inspect the ZIP directory read-only for both entries below. Select the entire outer file in the first field without renaming, extracting or taking just the inner APK.
- **B19 and B24 input 2 · DEMO24** → [CN 2.4 demo description](https://www.bilibili.com/video/BV1zJ411N7Qz/). Follow the Baidu share in the description and select the standalone trial APK directly. Example name `bh3-2.4.0-reference.apk`. It cannot replace SEA24.
- **B19 input 1 · CN19** → [CN 1.9 description](https://www.bilibili.com/video/BV1UU4u6yE8R/). Select the original APK from the Quark share directly. Example name `android_versions_v1_9.apk`. Local examples may differ from share names.
- **B19 and B24 input 3** → [7.0 PC description](https://www.bilibili.com/video/BV1xCpPezEeM/) for Tianyi or Xunlei links and access codes. The Tianyi sample is 37,956,872,714 bytes. Locate `BH3_Data/StreamingAssets`. Keep `Video/*.usm` and, for B19 only, `Audio/GeneratedSoundBanks/Windows/*.pck`. Select the parent `StreamingAssets`. Full local samples used about 6.24 GiB for B24 or 17.44 GiB for B19, plus build space.
- **B29 all three inputs** → [Google Drive reference folder](https://drive.google.com/drive/folders/1U5uptCrXs0wvHlpjF-bbF88SvTM2kHvV?usp=sharing). JP29, OBB190 and CN29 correspond to the APK, OBB and CN ZIP below. The OBB name can differ but its entire contents must match. Extract the CN ZIP and select `files` containing `Data/data`, `Resources`, `StreamingAsb` and `assets`. Skip the sibling `cache`.

**Expected entries inside SEA24**

```text
com.miHoYo.bh3oversea.apk
Android/obb/com.miHoYo.bh3oversea/main.141.com.miHoYo.bh3oversea.obb
```

**Example for a beginner** “Open the [2.4.0 download page](https://honkai-impact-3.en.uptodown.com/android/download/91139047) and choose the 1.38 GB APK for the first field. Leave it intact so I can check it. The other two inputs are the [demo APK](https://www.bilibili.com/video/BV1zJ411N7Qz/) and [7.0 video assets](https://www.bilibili.com/video/BV1xCpPezEeM/). You can skip running 7.0.”

**For agent verification**. These are builder references or local sample hashes. Spare beginners the full list. Verify loose 7.x assets by layout and contents. No verified hash is available for the complete 7.x download. For optional hash mismatches check the contents and builder results before judging by name.

| ID | Bytes | SHA-256 |
|---|---:|---|
| CN19 | 1155479822 | `672c3eadd1300accb265f09dfce52f05965b15e4b1a8d54114913f3f4f87d5be` |
| DEMO24 | 494904416 | `41b0dfa3ed7ffb07cee808acab3691c7ada5f28361023b0c88f3b2aa2a2af042` |
| SEA24 | 1479056975 | `1eb91352b4410aef96727b6b085f69d46f6a55de5d0e52cf15e0b1a4487f9ef8` |
| JP29 | 96004862 | `bcaa55f3b148cc307f24ad7b2139b5babeeaeb32fd0fa950d74b007c8a0e26f4` |
| OBB190 | 1917308294 | `9b5650ce9129d089f6ee0241363ce9a5fb368a068238bc77d14364f5e8626a56` |
| CN29 | 4167784763 | `a7ba9355c408c5814f758df98f9b96f735c06abae94ba05388d56a228ac1902a` |

### Which files should I download?

Use the selected game's input table and **current share listing**. Check local copies first. Tell the user which names and sizes to look for, what to skip, what to extract and which path to select. Inspect the listing when possible. If inaccessible, ask for a screenshot with account details hidden or a list of names and sizes before suggesting a large download.

- **B19 / B24** link to a full offline 7.0 setup. On the referenced Tianyi share, get only `bh3_7.0.zip` (about 35.35 GiB). Skip the Word tutorial. Check Xunlei and other listings separately. No need to run 7.0, install bundled tools or configure a server.
- **B29** uses `V2.9日服.apk`, `V2.9日服.obb` and `V2.9国服Resources.zip` from the reference share. Extract only the last one and select `files`. Skip 7.x.
- **Loose folders** can be downloaded selectively using the table above. Keep the hierarchy. **Single archive** with no online selection available? Download that archive and extract only the needed folders locally. **Split archives** such as `.7z.001` and `.002` require every volume of the same set together. Extract from the first volume. Do not mix sources.
- Budget space per drive for downloads, extracted files and build workspace. If already downloaded, locate and check the inputs without deleting originals. Distinguish duplicate folders using their contents and builder checks.

## 07 · Verify the downloads

Skip GitHub source archives for play. Get Builder Main and Supplements from the same game release even if versions differ. Verify published assets against their own `SHA256SUMS.txt` with `Get-FileHash -Algorithm SHA256`. Reuse identical supplements. Respect required checks versus reference hashes. B29's APK may trigger a reference warning, but the OBB must match exactly. Keep the original APK as build input.

## 08 · Install the Base and protect keys

Reuse a compatible Base or extract the [Windows x64 Base](https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases/latest) once to a short path such as `C:\B\构建器.exe`. Avoid nested folders. Before replacing it, back up and migrate `user-data/`, especially `keys/`. A blank key path uses a local generated key. Preserve the original key for updates. Never publish it or its password.

## 09 · Build the requested target

Import the intact main ZIP with **导入构建主包**, select the correct project, then **打开构建界面**. Select §06 inputs, supplement ZIP and output directory. Check paths. Build the requested ABI or **全部构建** for both. Check each result and the shared ZIP. B29 records `receipt.json`. Switch imported versions or use **恢复上一版** if needed. Never edit manifests to bypass validation.

## 10 · Install and play

Export the save outside the app before updating. Confirm permission before uninstalling or replacing data. Install the matching built APK, check [A32] or [X86] and import the unopened §06 ZIP from that same build in the launcher. B29 requires reimport after updates. Import `account.json` only if requested. Leave agreement decisions to the user. On B24 LDPlayer, if phone verification appears, confirm the prompt, deny phone permission and confirm the in-game notice. Verify entry to the playable bridge.

## 11 · Diagnose the first failure

Preserve the original run and inspect logs yourself when accessible. Ask for the first relevant error and log path if needed. Retry the failed step after correction.

- Import or toolchain mismatch: verify main ZIP, Base requirement and checksums.
- WinError 206: shorten paths. WinError 3: check incomplete extraction, missing files and path length.
- For local Gradle builds, inspect the failing target's `android-host.log` after `android-host failed`. For non-ASCII errors check the actual project path. B19 may need process-only short ASCII TEMP/TMP. B24 also needs a short ASCII output path. For `No matching distribution` check offline dependencies for the selected ABI.
- Partial success: retain good outputs and check each receipt. Install failures: check ABI, space and signing identity. Startup failures: check companion ZIP, local service logs and proxy settings.

## 12 · Report the verified outcome

Distinguish inputs ready, built, installed, resources loaded and playable. Give the highest verified step and next action first. Include game and package versions, APK and ZIP locations and SHA-256, key backup location if known, tests and gaps. Example: “X86 build verified. No device connected. Installation and gameplay remain untested.”

## 13 · Keep guidance current

Use latest game releases for Base requirements and the game README for inputs and devices. For development follow that repository's AGENTS.md where available and the [main package contract](main-package-contract.md).

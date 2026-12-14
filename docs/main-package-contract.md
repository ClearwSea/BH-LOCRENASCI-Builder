# 构建主包接入契约 / Main Package Contract (`host_api = 1`)

## 1. 主包 ZIP 结构

```text
main-manifest.json
app/launch_gui.py
app/...
```

## 2. `main-manifest.json` 规范

- **既有 2017 主包（保持原样兼容）**：
  - `format`: `"BH2017-main"`
  - `schema`: `1`
  - `host_api`: `1`
  - `toolchain_id` 沿用已发布的 1.0.0 工具链标识 `windows-x64-6a5f8789cabcc3c4`
  - `version`: SemVer（如 `"0.3.2"`）
  - `files`: `[{"path": "app/...", "size": <int>, "sha256": "<64-hex>"}]`

- **通用多版本主包（2018 及后续版本）**：
  - `format`: `"BH-LOCRENASCI-main"`
  - `project`: 子项目短标识（如 `"bh3-2018"`）
  - `display_name`: 界面显示名（如 `"崩坏3·2018 (SEA 2.4)"`）
  - 其余字段同上。

## 3. 1.1.0 架构能力和旧版兼容

两种格式的新主包均从目标底座的 `base-manifest.json` 读取 `toolchain_id`。双架构主包声明 `"supported_abis": ["armeabi-v7a", "x86"]`。没有声明时按 A32 处理。旧工具链标识仅用于兼容旧 A32 主包。实际构建目标由主包选择，底座负责校验能力与文件完整性。详见[双架构底座说明](dual-abi-1.1.md)。

## 4. 启动约定与配置隔离

- 底座通过 `tools/python/pythonw.exe -B -s app/launch_gui.py <base_dir>` 启动主包构建界面（工作目录为 `app/`）。
- 各子版本应在 `<base_dir>/user-data/` 下使用独立配置文件（2017 沿用 `settings.local.json`，2018 使用 `settings-bh2018.local.json`），避免切换版本时互相覆盖路径配置；签名密钥可统一存放在 `<base_dir>/user-data/keys/`。
- 客户端原包哈希仅作为参考值提示，不做整包强制阻断；仅对实际打补丁的原生库前像、必须资产结构及补充包 `supplements.json` 做精确校验。

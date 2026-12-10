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
  - `toolchain_id`: `"windows-x64-6a5f8789cabcc3c4"`
  - `version`: SemVer（如 `"0.3.2"`）
  - `files`: `[{"path": "app/...", "size": <int>, "sha256": "<64-hex>"}]`

- **通用多版本主包（2018 及后续版本）**：
  - `format`: `"BH-LOCRENASCI-main"`
  - `project`: 子项目短标识（如 `"bh3-2018"`）
  - `display_name`: 界面显示名（如 `"崩坏3·2018 (SEA 2.4)"`）
  - 其余字段同上。

## 3. 启动约定与配置隔离

- 底座通过 `tools/python/pythonw.exe -B -s app/launch_gui.py <base_dir>` 启动主包构建界面（工作目录为 `app/`）。
- 各子版本应在 `<base_dir>/user-data/` 下使用独立配置文件（2017 沿用 `settings.local.json`，2018 使用 `settings-bh2018.local.json`），避免切换版本时互相覆盖路径配置；签名密钥可统一存放在 `<base_dir>/user-data/keys/`。
- 客户端原包哈希仅作为参考值提示，不做整包强制阻断；仅对实际打补丁的原生库前像、必须资产结构及补充包 `supplements.json` 做精确校验。

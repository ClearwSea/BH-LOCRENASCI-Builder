# Agent 使用说明：构建与游玩（BH-TIMEMACHINE 通用版）

**新用户和协助游玩的 Agent 从这里开始。** 本页说明版本选择、下载测速、安装与游玩。开发或修改代码请转到对应子仓的开发约定。[B19 专属速查](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/blob/main/docs/agent-guide.md) · [B19 开发约定](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19/blob/main/AGENTS.md)

本指南面向协助用户下载、构建、安装和游玩 **BH-TIMEMACHINE** 系列离线版本的 AI / LLM / Agent。所有年份子仓共用同一个通用离线构建器底座（BH-LOCRENASCI-Builder），再按目标版本导入对应子仓的构建主包。

## 0. 第一步：先与用户确认版本与目标（必做）

不要默认用户已经搞清系列下有哪些仓库和版本。在动手下载或指导操作前，**必须先向用户说明当前可用版本并确认以下三件事**：

1. **要玩哪个版本？**（列明当前已公开版本，让用户明确选一个）：
   - **2017 版（V1.9 国服）**：[BH2017-LOCRENASCI-B19](https://github.com/ClearwSea/BH2017-LOCRENASCI-B19)（主包 BH2017-LOCRENASCI-B19-Builder-Main-v*.zip）
   - **2018 版（V2.4 东南亚服 + 国服体验版补全）**：[BH2018-LOCRENASCI-B24](https://github.com/ClearwSea/BH2018-LOCRENASCI-B24)（主包 BH2018-LOCRENASCI-B24-Builder-Main-v*.zip）
   - **通用离线构建器底座**：[BH-LOCRENASCI-Builder](https://github.com/ClearwSea/BH-LOCRENASCI-Builder)（Windows x64 工具链底座，所有版本共用，**本身不是游戏 APK**）
2. **想做什么？** 是「构建并安装到手机游玩」，还是「阅读/修改源码开发」？（用户只想玩时，直接走构建与游玩流程，不要让其先看代码结构。）
3. **目前手里已有哪些文件？** 仓库源码、Windows 底座 ZIP、主包 ZIP、补充资源 ZIP **都不能直接当游戏 APK 安装**，原始客户端和 7.x 资源也不在仓库内。先核对用户已有文件，再逐项补齐缺口。

## 1. 检查 GitHub 网络与下载条件

在下载 Release 大附件（通用底座约 1.1 GiB，补充包约数百 MiB）前，先在实际执行下载的环境中做有限的快速检查（单次超时约 10 秒、总时限约 20 秒；读取 1–4 MiB 小段数据测速，不要把测速变成整包下载）：

- 若连续超时、连接中断或速度持续低于约 200 KiB/s，**必须明确告知用户「当前环境到 GitHub 的网络连接质量较差」**，附上实测现象并主动给出可行的替代获取方案（如续传工具、用户已有代理、浏览器下载后交给 Agent 等）。
- 不向第三方中转发送 GitHub 凭据、签名密钥或存档，不关闭 TLS 校验；下载后对照官方 SHA256SUMS.txt 校验。

## 2. 收集最少的必要信息与环境核对

按当前步骤分批询问，不要一次性丢给新手一大张表单：

- **电脑环境**：优先使用 Windows x64 通用底座；其他系统无同等已验证流程，不可将 Windows 工具路径直接改写后声称可用。单轮完整构建在输入与工具体积之外需额外预留 **20 GiB**（多轮建议 **30 GiB 以上**）。
- **手机环境**：公开构建的游戏与内置 Python 运行时为 **ARM32**，不能仅凭「骁龙」「64 位」或 Android 版本判断可用性；设备需原生支持 ARM32 或具备有效系统转译层。项目不提供 TANGO，未实测设备/模拟器不承诺可玩。
- **安装类型**：首次安装还是覆盖更新？覆盖更新必须先在手机启动页导出存档，并保留原签名密钥。

## 3. 各版本所需材料对照

先从 [BH-LOCRENASCI-Builder Releases](https://github.com/ClearwSea/BH-LOCRENASCI-Builder/releases) 获取通用底座 BH-LOCRENASCI-Builder-Base-Windows-x64.zip（已有兼容底座直接复用），再按所选版本准备材料：

| 目标版本 | 构建主包与补充包（从对应子仓 Releases 获取） | 用户自备原始输入 | 最终构建产物 |
| --- | --- | --- | --- |
| **2017（V1.9）** | BH2017-LOCRENASCI-B19-Builder-Main-v*.zip + BH2017-LOCRENASCI-B19-Supplements-v*.zip | 1.9 国服 APK、2.4 参考客户端 APK（体验版）、7.x PC Windows StreamingAssets（直接含 Audio/ 与 Video/） | 崩坏3·2017 独立版.apk + client-videos.zip |
| **2018（V2.4）** | BH2018-LOCRENASCI-B24-Builder-Main-v*.zip + BH2018-LOCRENASCI-B24-Supplements-v*.zip | SEA 2.4 客户端 XAPK、国服体验版 2.4 APK、7.x PC Windows StreamingAssets（直接含 Audio/ 与 Video/） | 崩坏3·2018 独立版.apk + client-videos-24.zip |

若用户不知道原始客户端或 7.x 资源去哪里找，主动对照对应子仓 README 中的第三方参考视频提供线索（如 1.9 APK：BV1UU4u6yE8R；2.4 客户端参考：BV1zJ411N7Qz；7.x PC 资源参考：BV1xCpPezEeM），并明确提醒：**这些是第三方参考视频，需按视频说明获取对应客户端/资源，不是下载视频本身**；不得编造下载地址，也不得用其他版本或成品 APK 冒充。

## 4. 通用底座部署、主包导入与多版本切换

1. 将 `BH-LOCRENASCI-Builder-Base-Windows-x64.zip` 解压到较短目录（如 `C:\BH3Builder`，避免路径过深导致 Android 工具链失败），解压根目录为 `BH-LOCRENASCI-Builder/`。
2. 运行 `构建器.exe` → 点击「导入构建主包」→ 选择目标子仓的完整主包 ZIP（无需手动覆盖目录）。
3. 底座支持在同一目录内导入多个年份/版本主包并自由切换，也支持点击「恢复上一版」回退。主包校验失败或工具链不匹配时，保留当前可用版本并核对哈希或更新底座，**禁止手工修改清单绕过校验**。
4. **从旧 V0.1.7 底座迁移**：先解压新通用底座，将旧底座根目录下的 `user-data/`（尤其是 `user-data/keys` 中的原签名密钥）完整复制到新底座根目录，再导入新版主包。

## 5. 构建与签名注意事项

- 在构建界面中依次选择对应版本的原始客户端、7.x `StreamingAssets` 目录、补充资源包与输出目录。
- 密钥路径留空时构建器会自动生成并复用 `user-data/keys` 中的本机签名密钥；覆盖更新必须沿用原签名密钥。
- 失败时优先查看输出目录内的构建回执与日志（不要盲目删除历史证据或强行覆盖已存在的非空工作目录）。

## 6. 手机安装、存档与首次游玩

1. 将生成的 APK 与**同次构建生成的视频包**（2017 为 `client-videos.zip`，2018 为 `client-videos-24.zip`）传到手机；如需导入已有存档则一并传入 `account.json`。
2. 首次直接安装 APK；覆盖安装前务必先在原应用启动页点击「导出当前存档」备份到应用目录外，并确认使用同一签名密钥。
3. 打开应用启动页 → 选择资源包（选同次生成的视频包，**不要选 Windows 底座 ZIP、主包 ZIP 或补充资源 ZIP**，也不要手动解压）。
4. 在启动页选择已有 `account.json`，或直接打开内置「存档编辑」使用新号/满级模板新建存档。更换存档后点击开始游戏会直接导入且不自动备份旧档，保留进度须先导出。
5. 进入登录页后任意输入账号密码（或选游客入口）即可本地离线登录，无需官方账号。

## 7. 常见问题：从证据定位

| 现象 | 优先检查 |
| --- | --- |
| 找不到原始客户端或 7.x 资源 | 仓库与底座均不含游戏文件；向用户明确缺哪一项并提供对应子仓 README 的第三方参考线索 |
| 「7.x 目录缺少 Audio/Video」 | 确认选中的是直接包含 `Audio/` 和 `Video/` 的 `StreamingAssets` 目录，而非上一级游戏目录 |
| 主包校验失败 / 工具链不匹配 | 确认选的是主包 ZIP（而非底座、补充包或手机视频包）；核对 `SHA256SUMS.txt` 与底座版本 |
| APK 安装失败 / 签名冲突 | 检查手机是否支持 ARM32、剩余空间与签名是否一致；**先保护外部存档备份，不要直接卸载** |
| 启动页卡住或服务端报错 | 收集启动页原始错误、本地服务日志与手机型号；区分资源包选错、空间不足与设备不兼容 |

## 8. 最终交付核对

向用户交付时，写明：**所选版本与主包版本、APK 与视频包路径及 SHA-256、签名密钥备份位置、已通过与待实机验证项**，并给出一小段直接可照做的手机安装启动步骤。不得把「克隆了仓库」或「脚本退出」当作可玩交付；未做真机测试时明确标明「构建成功，实机待验证」。

各子仓源码开发规范见对应子仓的 `AGENTS.md`（如有），底座主包接入契约见 [main-package-contract.md](main-package-contract.md)。

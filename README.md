# W203DS Pixel Edition · Android 14 (RC2.13)

面向 **中兴 ZTE W203DS**（紫光展锐 T770 / UMS9620，6GB RAM，1920×1200 90Hz，原厂产品 `p720p01`）的非官方 **Android 14 Pixel Tablet 体验版**，提供**小白可直接使用的一键刷机包**、完整救砖路线与针对 T770 硬件深度调优的流畅配置。

> ### ⚠️ 刷机前劝退必读（极其重要！）
> 1. **这是纯正原生安卓（AOSP + Pixel + Google 全家桶），不是国产定制系统！**
>    - 本 ROM 以 **Google 服务（GMS / Play 商店）** 为核心，**没有**国产应用商店、国内云服务或本土化保姆套件。
>    - **如果你不具备正常的国际互联网访问能力（自备可用网络环境），千万不要刷本 ROM！** 连不上 Google 生态，开机向导、Play 商店、软件安装与日常更新都会寸步难行，刷完基本等于半块砖。
>    - 本包仅提供纯净空壳工具，**不提供、不内置任何网络订阅或节点配置**，网络环境请完全自理。
> 2. **严格限制机型与解锁状态（本包不含解 BL 工具！）**：
>    - 仅适用于**已解锁 Bootloader 的中兴 W203DS（`p720p01`）**，严禁刷入其他机型；刷机完成后**切勿重新锁定 Bootloader**。
>    - **本一键包不包含 Bootloader 解锁工具或魔改 U-Boot 引导镜像**（未经跨机独立复现的底层引导镜像公开分发风险极高）。未解锁的新机请先自行完成解锁再使用本包；技术原理与上游参考：[TomKing062/CVE-2022-38694_unlock_bootloader](https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader)（含同平台 W202DS 记录 [Issue #337](https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader/issues/337)）及 [TheGammaSqueeze/UnisocBypass](https://github.com/TheGammaSqueeze/UnisocBypass)（UMS9620 `magic64` 保签名补丁思路，**切勿将 T820 偏移直接套用于 W203DS**）。
> 3. **先备后悔药**：刷机有清数据或变砖风险，动手前请先阅读 [Windows 展锐 AutoD 救砖文档](docs/03-rescue.md) 确认原厂恢复通道。

---

## 首页与实机界面展示

### 1:1 Pixel Tablet 桌面（Material You 动态取色 + 圆形天气小组件）
![W203DS Pixel Edition 首页桌面](docs/images/home-desktop.png)

| Material You 壁纸与样式 | 大屏多任务视图 | GrapheneOS 相机 v95 |
| :---: | :---: | :---: |
| ![壁纸与样式](docs/images/wallpaper-style.png) | ![多任务](docs/images/recents.png) | ![相机](docs/images/camera-graphene.png) |

---

## 最新版本：Android 14 RC2.13（2026-12-24 一键发布版）

### 核心特性与功能展示
- **纯正 Pixel Tablet Android 14 体验**：基于 `AP2A.240905.003` + **Pixel Tablet Experience Suite v3.0** + **MindTheGapps 14**，保留 W203DS 原厂内核、驱动、触控、四向旋转、键盘触摸板与设备校准数据。
- **安全永久安装路线**：A 槽启动，`dm-verity=enforcing`，`SELinux=Enforcing`；刷机脚本**仅写入 `super`、`vbmeta_system_a`、`vbmeta_product_a`（及可选 Magisk 31.1 `boot_a`）**，绝不触碰原厂 `vbmeta_a`、`vendor_boot_a`、`dtbo_a` 与 B 槽。
- **GrapheneOS Camera v95**：替换高兼容性开源相机，拍照录像稳定不闪退。
- **Breezy Weather v6.2.3 圆形天气组件**：完美替代国内受限的 Google 天气，原生支持 Material You 圆形小组件与国内气象数据源。
- **针对 T770 + 6GB 内存的深度流畅度调优（实测数据）**：
  - 关闭拖垮 Mali-G57 的全屏实时高斯模糊（`disable_window_blurs=1`）
  - 锁定全程 **90Hz**（消除手指抬起 200ms 惯性掉回 60Hz 的顿挫）+ **0.5x** 动画缩放
  - 开启 Android 14 后台缓存进程冻结（`cached_apps_freezer=enabled`）+ 持久化内存调优（`swappiness=40`、`page-cluster=0`）
  - 核心系统与桌面 ART 预编译：**NexusLauncher 掉帧率从 33.83% 降至 3.71%，中位数帧耗时从 24ms 降至 6ms，GPU 90th 从 18ms 降至 5ms**。
- **零个人隐私打包**：纯净系统与通用插件包，不含任何个人账号、聊天记录、订阅配置或专用企业插件；43 款常用应用实机全量启动验证 0 崩溃。

---

## 小白三步一键刷机指南

前往 [**GitHub Releases (`v2.13-a14`)**](https://github.com/Wanha1/W203DS-Pixel-Edition/releases/tag/v2.13-a14) 下载以下 **3 个文件**（受单文件 2GB 限制，系统镜像拆为两卷，脚本会自动合并校验，无需安装 7-Zip）：

1. `W203DS-A14-RC2.13-OneClick-Tools-and-Plugins.zip`（约 606 MB，含 `adb/fastboot`、一键脚本、内核与全部插件）
2. `super.sparse.img.part1`（约 1.5 GB）
3. `super.sparse.img.part2`（约 1.2 GB）

### 操作步骤
1. **解压并放好镜像**：解压 `W203DS-A14-RC2.13-OneClick-Tools-and-Plugins.zip`，将 `super.sparse.img.part1` 和 `super.sparse.img.part2` 直接放到解压后的文件夹内。
2. **第 1 步 — 刷入系统 ROM**：平板关机后按住 **音量下 + 电源键** 进入 Fastboot 模式连接电脑，双击运行 **`1_一键刷入系统ROM.bat`**。脚本会自动合并镜像、校验 SHA-256、核对机型并刷入（首次从原厂系统刷入请选择清除数据 `Y`，推荐同时刷入 Magisk 31.1 Root 内核 `Y`）。
3. **第 2 步 — 开机一键装插件与流畅优化**：首次开机进入桌面后，在「设置 → 关于平板电脑」连点版本号打开开发者选项并开启 **USB 调试**，连接电脑双击运行 **`2_开机一键装插件与流畅优化.bat`**，按提示选择可选插件并在完成后重启一次，即可体验完整版。

### 第 2 步一键包内置插件与优化清单
- **Magisk 模块**：`LSPosed v2.2.3 (7982)`、`PlayIntegrityFork v19`、`bindhosts`（系统级广告拦截）、`zygisk-detach`、可选 `YouTube Morphe` & `YT Music Morphe`
- **实用工具 App**：`Magisk v31.1`、`Breezy Weather v6.2.3`、`AdClose 4.3.2`、`GKD v1.13.2`、可选 `WAuxv`、可选纯净空壳 `FlClash`（不含任何订阅）
- **自动配置**：Magisk DenyList 防检测、卸载冗余 Google 天气、T770 流畅度全套调优与开机持久化脚本、核心应用 ART 预编译

---

## 关于 W201DS / W202DS / W205DS 等同平台兄弟机型

- **严禁直接刷入本仓库 W203DS 的 `super.sparse.img` 或 `boot_magisk_31.1.img`！** 虽然同为 `ums9620 / P720P01`，但运营商底层 `vendor/odm` 与 AVB 校验不同，硬刷会卡重启。
- **W210DS（逍遥 20）** 已更换展锐 T820 + Android 15，**彻底不通用，切勿尝试**。
- **兄弟机型适配方式**：须先用各自型号的方法解锁并备份本机原厂分区，仅提取本包上层 `system_a / system_ext_a / product_a` 搭配本机原厂 `vendor_a / odm_a / vendor_dlkm_a` 重新打包 `super`（或通过 `fastbootd` 仅刷上层三分区，实验性）；开机后的 **第 2 步插件与流畅度优化脚本对 201 / 202 / 205 完全通用**。

---

## 未解锁 Bootloader 怎么办？（解锁项目参考与豆包食用方法）

本一键包**不含解 BL 工具或魔改 U-Boot 镜像**。如果你还没解锁，可以借助以下开源参考项目配合 **豆包**（或任意 AI 助手）一步步操作，**每做一步先截图/贴输出让它核对，千万不要盲敲命令**：

### 参考项目
- **[TomKing062/CVE-2022-38694_unlock_bootloader](https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader)**：展锐全系（含 `ums9620` / T770 / T760 / T820）底层刷写（`spd_dump`）与解锁主项目。
- **[CVE-2022-38694 Issue #337（W202DS 实录）](https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader/issues/337)**：同平台兄弟机 ZTE W202DS 的完整 SPL 法解锁步骤与日志（**仅供参考流程，勿直接照搬文件到 W203DS**）。
- **[TheGammaSqueeze/UnisocBypass](https://github.com/TheGammaSqueeze/UnisocBypass)**：已熔断 `UMS9620` 上保留原厂签名并持久化解锁的 `magic64` U-Boot 打包思路（**内置偏移是 T820 的，严禁直接套用 W203DS**）。

### 豆包食用方法（直接复制下面这段发给豆包）
```text
我有一台中兴平板 W203DS（紫光展锐 T770 / UMS9620，原厂系统 P720P01），现在想给它解锁 Bootloader，然后刷入 W203DS Pixel Edition Android 14。
我是完全的小白，电脑是 Windows。请你一次只教我一步，等我把命令行输出或截图发给你确认没问题，再教下一步。

参考资料：
1. 展锐解锁主项目：https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader
2. 同平台 W202DS 实录（仅作流程参考，不要照搬镜像）：https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader/issues/337
3. UMS9620 magic64 保签名补丁思路（不要直接用里面的 T820 偏移）：https://github.com/TheGammaSqueeze/UnisocBypass
4. 本机注意事项：W203DS 的 U-Boot 锁分支与 W202DS 不同，普通 spl-unlock.bin 恢复原厂 U-Boot 后会失效；动手前必须先帮我备份原厂 uboot / boot / vendor_boot / dtbo / vbmeta / super。

先从「如何打开 USB 调试、核对我的原厂版本号，以及确认当前是不是已经解锁」开始教我。
```

**使用提醒**：
- 先用 `fastboot getvar unlocked` 或重启看是否有 `INFO: LOCK FLAG IS : UNLOCK!!!` / 橙色警告，确认你确实还没解锁再折腾。
- 解锁会**清空平板所有数据**，操作前务必备份重要文件；**绝对不要**把别人网盘里来路不明的 W202DS/T820 `uboot` 或 `spl` 直接刷进 W203DS。

---

## 进阶文档与救砖指引

1. [设备识别、解锁及原厂备份](docs/01-unlock-backup.md)
2. [ROM 构建、预检与永久安装](docs/02-rom-install.md)
3. [Windows 展锐 AutoD 救砖（重点）](docs/03-rescue.md)
4. [踩坑实录、后装修复与验收](docs/04-pitfalls-acceptance.md)
5. [工具官方链接、版本与授权范围](docs/05-downloads.md)
6. [RC2.13 镜像校验清单](release/rc2.13-manifest.json) | [历史 Android 13 RC2.5 清单](release/rc2.5-manifest.json) | [GitHub Releases](../../releases)

---

## English Summary

Unofficial **Android 14 Pixel Tablet Edition (RC2.13)** for the **ZTE W203DS** (Unisoc T770 / UMS9620 / `p720p01`), featuring a beginner-friendly two-step Windows one-click flasher (`1_一键刷入系统ROM.bat` + `2_开机一键装插件与流畅优化.bat`), Pixel Tablet Experience Suite v3.0, GrapheneOS Camera v95, Breezy Weather Material You widget, and hardware-tuned 90Hz performance optimizations (reducing NexusLauncher jank from 33.83% to 3.71%). **Pure AOSP + Google GMS environment — requires working access to Google services.** Only for bootloader-unlocked ZTE W203DS devices; do not relock the bootloader.

## License

Project-authored documentation and scripts: Apache-2.0. Upstream projects, notices, trademarks, and third-party modules retain their respective licenses. No warranty or affiliation with ZTE or Google. See [NOTICE](NOTICE.md).
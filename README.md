# W203DS Pixel Edition · Android 14 (RC2.13)

把 **中兴 ZTE W203DS** 一键变成 **原生 Pixel Tablet Android 14**（全程 90Hz 丝滑流畅 + Google 全家桶 + 开机自动装好实用插件），**纯小白双击脚本、一路按回车就能刷完**。

## 先花 30 秒自查：你的平板能不能直接刷？

| 检查项 | 要求 | 不满足怎么办？ |
| :--- | :--- | :--- |
| **1. 机型** | 必须是 **中兴 ZTE W203DS** | 其他型号（W201DS / W202DS / W205DS / W210DS）**切勿直接刷入** |
| **2. 解锁状态** | **已解锁 Bootloader**（开机有 `UNLOCK` / 橙色英文提示） | **本一键包不含解 BL 工具！** 不想折腾命令行的纯小白建议先找有展锐经验的人远程解锁；想自己动手请看文末「未解锁怎么办」 |
| **3. 网络环境** | 自备能正常访问 **Google / Play 商店** 的网络 | 本系统是纯原生谷歌系统，**没有国产应用商店**，不提供也不内置任何节点订阅；没有外网环境**千万别刷** |

> **安全提醒**：首次从原厂刷入会清空平板数据，请提前备份照片/文件；刷机完成后**切勿重新锁定 Bootloader**。

---

## 刷完长什么样？（实机截图）

![W203DS Pixel Edition 首页桌面](docs/images/home-desktop.png)

| Material You 动态取色 | 大屏多任务视图 | GrapheneOS 相机 v95 |
| :---: | :---: | :---: |
| ![壁纸与样式](docs/images/wallpaper-style.png) | ![多任务](docs/images/recents.png) | ![相机](docs/images/camera-graphene.png) |

---

## 纯小白 4 步全自动刷机教程（Windows 电脑）

### 第 1 步：下载这 3 个文件
打开 [**Releases 下载页 (`v2.13-a14`)**](https://github.com/Wanha1/W203DS-Pixel-Edition/releases/tag/v2.13-a14)，把下面 3 个文件全下到电脑：

1. `W203DS-A14-RC2.13-OneClick-Tools-and-Plugins.zip`（约 603 MB，含工具、一键脚本与全部插件）
2. `super.sparse.img.part1`（约 1.5 GB）
3. `super.sparse.img.part2`（约 1.2 GB）

> **小白偷懒提示**：只解压第 1 个 `.zip` 就行；`part1` 和 `part2` **直接留在电脑「下载」文件夹里不用动**（或者拖进解压后的文件夹），脚本会自动找齐并合并校验！

### 第 2 步：双击运行 `1_一键刷入系统ROM.bat`
1. 打开解压后的文件夹，双击 **`1_一键刷入系统ROM.bat`**（不要在压缩软件里直接双击）。
2. 让平板进入 Fastboot 并插上数据线：
   - **懒人法**：如果平板现在是开机的且已经打开 USB 调试，直接插上线，脚本会自动帮你重启进 Fastboot。
   - **按键法**：平板先彻底关机，同时按住 **音量下键 + 电源键**，看到屏幕出现英文 Fastboot 界面后松手，插上数据线。
3. 脚本会自动校验镜像、核对机型与解锁状态。接下来问你“是否刷 Magisk Root / 是否清除数据”，**纯小白直接连按两次【回车键】**即可，等待 1–2 分钟刷完会自动重启。

### 第 3 步：首次开机【千万别连 Wi-Fi】！
- 首次开机约需 1–3 分钟，看到“欢迎”设置向导时，**千万不要连 Wi-Fi**！
- 直接点击 **「离线设置 / 跳过」**，一路跳过先进到桌面（如果这时连了普通国内 Wi-Fi，系统会一直卡在“正在检查更新”进不去桌面）。

### 第 4 步：开 USB 调试 + 双击 `2_开机一键装插件与流畅优化.bat`
1. 在平板桌面打开 **「设置 → 关于平板电脑」**，连续快速点击最底部的 **「版本号」7 次**，直到提示“已处于开发者模式”。
2. 返回打开 **「设置 → 系统 → 开发者选项」**，打开 **「USB 调试」**。
3. 插上数据线，平板弹出“允许 USB 调试吗？”时，勾选 **「一律允许」** 并点 **「允许」**。
4. 回到电脑双击 **`2_开机一键装插件与流畅优化.bat`**，全程遇到提问**直接按【回车键】**；途中脚本会自动打开 Magisk 引导你点一次 **「允许 Root 授权」**，全部装完按回车重启一次，大功告成！

> **重启后推荐顺手做的小事**：长按桌面空白处 → 微件 → 添加 **Breezy Weather** 圆形天气小组件；有需要可在下拉通知栏点 LSPosed 通知开启 **AdClose** 拦截 App 开屏广告。

---

## 小白常见卡点 10 秒急救

- **Q1：平板进了 Fastboot 也插了线，但脚本一直提示“未检测到 Fastboot 设备”？**
  - **99% 是缺驱动**，不用下任何第三方驱动精灵！打开 Windows **「设置 → Windows 更新 → 高级选项 → 可选更新 → 驱动程序更新」**，勾选带有 **Android / Google Bootloader Interface** 的驱动点击安装，装完立刻识别！同时确认用的不是“纯充电线”，尽量插电脑主板后置 USB 口。
- **Q2：首次开机不小心连了 Wi-Fi，一直卡在“正在检查更新”？**
  - 点左上角返回键回到 Wi-Fi 界面，断开 Wi-Fi，选择 **「离线设置 / 跳过」** 先进入桌面即可。
- **Q3：运行第 2 个脚本时，一直提示未检测到平板？**
  - 检查平板屏幕上是否弹出了“允许 USB 调试”窗口没点；或者把数据线拔了重插一次。
- **Q4：刷坏了 / 想回原厂怎么办？**
  - 只要不重新锁 BL 就不会变真砖。原厂恢复方法见 [Windows 展锐 AutoD 救砖文档](docs/03-rescue.md)。

---

## 进阶详情与技术资料（按需展开）

<details>
<summary><b>点此展开：系统详细特性、T770 流畅度实测数据与内置插件清单</b></summary>

- **底层基线**：`AP2A.240905.003` + **Pixel Tablet Experience Suite v3.0** + **MindTheGapps 14**，完整保留 W203DS 原厂内核、驱动、触控、四向旋转、键盘触摸板与校准数据。
- **安全永久安装路线**：A 槽启动，`dm-verity=enforcing`，`SELinux=Enforcing`；刷机脚本**仅写入 `super`、`vbmeta_system_a`、`vbmeta_product_a`（及可选 Magisk 31.1 `boot_a`）**，绝不触碰原厂 `vbmeta_a`、`vendor_boot_a`、`dtbo_a` 与 B 槽。
- **针对 T770 + 6GB 内存的深度流畅度调优（实测数据）**：
  - 关闭拖垮 Mali-G57 的全屏实时高斯模糊（`disable_window_blurs=1`）
  - 锁定全程 **90Hz**（消除手指抬起 200ms 惯性掉回 60Hz 的顿挫）+ **0.5x** 动画缩放
  - 开启 Android 14 后台缓存进程冻结（`cached_apps_freezer=enabled`）+ 持久化内存调优（`swappiness=40`、`page-cluster=0`）
  - 键盘触控板默认开启轻触点击、双指右键与右下角右键区
  - 核心系统与桌面 ART 预编译：**NexusLauncher 掉帧率从 33.83% 降至 3.71%，中位数帧耗时从 24ms 降至 6ms，GPU 90th 从 18ms 降至 5ms**
- **第 2 步一键包内置插件清单（零个人隐私打包）**：
  - **Magisk 模块**：`LSPosed v2.2.3 (7982)`、`PlayIntegrityFork v19`、`bindhosts`（系统级广告拦截）、`zygisk-detach`（自动脱钩 YT/YTM 防 Play 覆盖）、可选 `YouTube Morphe` & `YT Music Morphe`
  - **实用 App**：`Magisk v31.1`、`GrapheneOS Camera v95`（已内置系统）、`Breezy Weather v6.2.3`、`AdClose 4.3.2`、`GKD v1.13.2`、可选 `WAuxv`、可选纯净空壳 `FlClash`（不含任何订阅）

</details>

<details>
<summary><b>点此展开：关于 W201DS / W202DS / W205DS / W210DS 等同平台兄弟机型</b></summary>

- **严禁直接刷入本仓库 W203DS 的 `super.sparse.img` 或 `boot_magisk_31.1.img`！** 虽然 W201DS / W202DS / W205DS 同为 `ums9620 / P720P01`，但运营商底层 `vendor/odm` 与 AVB 校验不同，硬刷会卡重启。
- **W210DS（逍遥 20）** 已更换展锐 T820 + Android 15，**彻底不通用，切勿尝试**。
- **兄弟机型适配方式**：须先用各自型号的方法解锁并备份本机原厂分区，仅提取本包上层 `system_a / system_ext_a / product_a` 搭配本机原厂 `vendor_a / odm_a / vendor_dlkm_a` 重新打包 `super`；开机后的 **第 2 步插件与流畅度优化脚本对 201 / 202 / 205 完全通用**。

</details>

<details>
<summary><b>点此展开：未解锁 Bootloader 怎么办？（参考项目与豆包一步步解锁提示词）</b></summary>

本一键包**不含解 BL 工具或魔改 U-Boot 镜像**（未经跨机独立复现的底层引导镜像公开分发变砖风险极高）。如果你还没解锁且不想折腾命令行，建议先找有展锐经验的人远程解锁；如果你想自己研究，可以借助以下开源参考项目配合 **豆包**（或任意 AI 助手）一步步操作，**每做一步先截图/贴输出让它核对，千万不要盲敲命令**：

- **[TomKing062/CVE-2022-38694_unlock_bootloader](https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader)**：展锐全系（含 `ums9620` / T770 / T760 / T820）底层刷写（`spd_dump`）与解锁主项目。
- **[CVE-2022-38694 Issue #337（W202DS 实录）](https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader/issues/337)**：同平台兄弟机 ZTE W202DS 的完整 SPL 法解锁步骤与日志（**仅供参考流程，勿直接照搬文件到 W203DS**）。
- **[TheGammaSqueeze/UnisocBypass](https://github.com/TheGammaSqueeze/UnisocBypass)**：已熔断 `UMS9620` 上保留原厂签名并持久化解锁的 `magic64` U-Boot 打包思路（**内置偏移是 T820 的，严禁直接套用 W203DS**）。

**豆包食用方法（直接复制发给豆包）**：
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

</details>

<details>
<summary><b>点此展开：进阶文档、镜像校验清单与开源协议</b></summary>

1. [设备识别、解锁及原厂备份](docs/01-unlock-backup.md)
2. [ROM 构建、预检与永久安装](docs/02-rom-install.md)
3. [Windows 展锐 AutoD 救砖（重点）](docs/03-rescue.md)
4. [踩坑实录、后装修复与验收](docs/04-pitfalls-acceptance.md)
5. [工具官方链接、版本与授权范围](docs/05-downloads.md)
6. [RC2.13 镜像校验清单](release/rc2.13-manifest.json) | [历史 Android 13 RC2.5 清单](release/rc2.5-manifest.json) | [GitHub Releases](../../releases)

**License**：Project-authored documentation and scripts: Apache-2.0. Upstream projects, notices, trademarks, and third-party modules retain their respective licenses. No warranty or affiliation with ZTE or Google. See [NOTICE](NOTICE.md).

</details>

---

## English Summary

Unofficial **Android 14 Pixel Tablet Edition (RC2.13)** for the **ZTE W203DS** (Unisoc T770 / UMS9620 / `p720p01`), featuring a beginner-friendly two-step Windows one-click flasher (`1_一键刷入系统ROM.bat` + `2_开机一键装插件与流畅优化.bat` with auto-split detection, ADB-to-Fastboot auto-reboot, unlock check, and guided Magisk authorization), Pixel Tablet Experience Suite v3.0, GrapheneOS Camera v95, Breezy Weather Material You widget, and hardware-tuned 90Hz performance optimizations (reducing NexusLauncher jank from 33.83% to 3.71%). **Pure AOSP + Google GMS environment — requires working access to Google services.** Only for bootloader-unlocked ZTE W203DS devices; do not relock the bootloader.

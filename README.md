# W203DS Pixel Edition · Android 13

面向中兴 W203DS（展锐 UMS9620，原厂产品 P720P01）的非官方 Android 13 平板适配项目。由一台实机从 2026 年 10 月的解锁、原厂备份和 GSI 实验，经过 12 月的触控、旋转、键盘、Google 服务、启动信任链及救砖专项，最终进入可日用的永久安装版本。

> **请先读完再操作。** 这不是中兴、Google 或 Pixel 官方产品，也不是整个 W2xxDS 系列的通刷 ROM。仅在一台 W203DS 上验证过。刷机可能清除数据、损坏系统或影响保修；必须先确认可复用的原厂备份与恢复通道。不要重新锁定 Bootloader。

## 当前版本：RC2.5（2026-12-17 构建；2026-12-20 日用验收）

- Android 13，AOSP 衍生平板体验，保持 W203DS 原厂内核、驱动、设备校准数据。
- 永久安装路线：保留原厂顶层 AVB、boot、vendor_boot、dtbo 以及 vendor/odm/vendor_dlkm；仅重建系统逻辑分区与 system/product 的子校验镜像。
- 原机已成功启动，A 槽，SELinux Enforcing；Bootloader 维持 unlocked/orange。
- 触控、键盘触摸板、四方向旋转、分屏等日用功能；Google 服务与可选的 Root 环境。运行时修复与基础镜像分开。
- 救砖路线已在 RC1 启动循环事故中实测并完整回读验证。

## 下载与操作
1. [设备识别、解锁及原厂备份](docs/01-unlock-backup.md)
2. [ROM 构建、预检与永久安装](docs/02-rom-install.md)
3. [Windows 展锐 AutoD 救砖（重点）](docs/03-rescue.md)
4. [踩坑实录、后装修复与验收](docs/04-pitfalls-acceptance.md)
5. [工具官方链接、版本与授权范围](docs/05-downloads.md)
6. [原机 RC2.5 镜像校验清单](release/rc2.5-manifest.json)；[GitHub Releases](../../releases)

**发布范围说明：** 仓库及 Release 是开放的研究、重建及恢复工具包，而不是含厂商固件的通刷镜像。原机完整 RC2.5 super 含中兴专有 vendor/odm 和 Google 组件，不能凭本项目许可证再分发；此处不包含私有固件、第三方 APK、设备身份、校准数据、个人 AVB 私钥。机主须以自己合法取得、匹配型号的输入重建 ROM。原机 SHA-256 供验证历史镜像，不意味着其他输入会产生相同哈希。未完成独立干净环境的整套可重复构建及其他设备验证，不承诺一键刷入。

## 仓库结构

- docs/：逐步教程、故障恢复、踩坑、验收及下载链接。
- scripts/：只读设备检查、镜像校验、可选的日用设置修复。
- release/：历史 RC2.5 版本元数据和校验记录。
- build/：重建所需输入、流程及经审查的可公开代码（请按构建说明准备独立输入）。

## English

Unofficial Android 13 adaptation for the ZTE W203DS (UMS9620/P720P01). The project documents a verified single-device permanent-installation route and Windows AutoD recovery, plus tools for verification and runtime configuration. It does NOT redistribute proprietary ZTE or Google firmware, device-unique partitions, or private AVB keys. Read the Chinese procedures and validate your own matching backup before writing any partition.

## License

Project-authored documentation and utilities: Apache-2.0. Upstream code, notices, trademarks and proprietary components retain their respective terms. No warranty or affiliation with ZTE or Google. See [NOTICE](NOTICE.md).

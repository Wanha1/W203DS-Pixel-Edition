# RC2.5 本地重建输入契约

基础 ROM 历史构建采用 AOSP Android 13，设备产品 p720p01_a13_v2-user。该版本使用已有 AOSP 构建输出及匹配原厂分区输入，而不是普通第三方 GSI。原机存在本地私有的原厂/Google 二进制和签名键，公共仓库不包含这些文件。

- `stock/`：机主原厂 super、物理引导及 AVB 分区备份，已校验分区布局；提取原厂 vendor、odm、vendor_dlkm 等，保留字节内容。
- `aosp/`：合法取得的 AOSP Android 13 源码及适配产品树，原机使用 JDK11，输出 out-p720p01-v29-user-policy。
- 可选 Google 组件：MindTheGapps-13.0.0-arm64-20231025_200931.zip；另有合法取得的 NikGapps addon 及本地外观资源。不得自动下载来源不明文件。
- 机主自行管理的 AVB 签名键；不要公开，生成新键也不能保证与厂商原有信任链兼容。
- 源码须正确生成 system、system_ext、product 及相应 file_contexts、fs_config、SELinux policy。使用原厂 super metadata/group geometry，并按实机分区尺寸校验。
- 安装仅 super、vbmeta_system_a、vbmeta_product_a。保留顶层 vbmeta、boot、vendor_boot、dtbo 和原厂硬件分区。

原机完整历史包的摘要在 release/。另行构建的镜像应独立验证 lpdump/lpunpack、AVB、secilc、checkvintf、priv-app 审核和整机备份恢复。在未完成干净环境重建与独立实机测试前，不推荐将自己的生成物分享为通刷包。

## 公开的历史配置和打包器

`device/zte/` 提供经挑选的原机文本设备配置，包含产品 makefile、板级配置、VINTF、触控 IDC、启动配置、字体配置和 overlay 配置。它不是完整 AOSP 源码树：历史 makefile 仍引用原机自制应用、媒体、字体、键盘资源、上游 AOSP/LineageOS 组件及 overlay 等尚未完成公开审计的依赖。请勿直接覆盖工作中的设备树；按原机配置逐项移植，并自行依法准备或移除非必需外观/应用依赖。不要把旧 DSU boot HAL 配置当作万能补丁。

`package_rc25.py` 是原机 RC2.5 打包器的公开版本，已移除个人路径，增加新输出目录检查、显式执行和输入 ZIP 路径边界检查。只处理本机文件，从不调用 adb/fastboot；原机私钥不包含在内，并改为强制机主自备兼容签名键。代码保留实际使用的 GApps 打包依赖，未经授权不要公开打包后的镜像；纯 AOSP 无 Google 组件的变种尚未独立验证。

Linux/WSL 示例（先准备全部输入再执行；每次用新输出目录）：

```bash
export W203DS_BUILD_ROOT=/path/to/dedicated-w203ds-build
export W203DS_AOSP=/path/to/aosp13
export W203DS_STOCK_BACKUP=/path/to/own-stock-backup
export W203DS_STOCK_EXTRACTED=/path/to/own-extracted-super
export W203DS_STOCK_HW_UNPACKED=/path/to/own-unpacked-vendor-odm
export W203DS_GMS_DIR=/path/to/own-gapps-inputs
export W203DS_AVB_KEY=/path/to/private-compatible-avb-key.pem
# 可选 W203DS_LTR_APK 为用户自己依法获得的 LauncherThemeRouting.apk
# 依赖实际 out-p720p01-v29-user-policy/target/product/p720p01_v2：
# system.img, system_ext/, product/, obj/ 等原机构建输出。
python3 build/package_rc25.py --execute
```

`W203DS_STOCK_EXTRACTED` 需 vendor_a.img、odm_a.img、vendor_dlkm_a.img；`W203DS_STOCK_BACKUP` 需 boot_a.bin、vbmeta_vendor_a.bin、vbmeta_odm_a.bin、vbmeta_system_ext_a.bin 等与实机对应的文件。解包目录含 stock-vendor、stock-odm 及对应 SELinux/VINTF 内容。HBin 默认由 AOSP 输出位置确定；先核查主机工具（avbtool、lpmake、lpunpack、lpdump、simg2img、img2simg、mkfs.erofs、e2fsck、secilc、checkvintf）。具体完整输入依赖见代码。

GApps 历史输入：MindTheGapps-13.0.0-arm64-20231025_200931.zip，以及 NikGapps-Addon-13-*-20260204-signed.zip（GBoard、GoogleChrome、GoogleClock、GoogleCalendar、GoogleContacts、GoogleCalculator、GoogleFiles、GoogleSounds、DigitalWellbeing、Gmail、Drive）。只有合法来源且经过校验的输入才应使用。代码不会下载文件。输出目录 work-rc25-public 和 release-rc25-local 必须事先不存在；输出镜像和原厂引用仅供本人使用。原机签名与包哈希不是对新生成镜像的兼容性背书。

该公开版静态语法校验不等于完整重建验证；由于本地敏感输入未发布，其他机主需要进行独立验证。
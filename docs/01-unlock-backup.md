# 01｜识别设备、解锁、原厂备份

## 1. 确定型号

唯一硬件验证对象：中兴 W203DS、UMS9620；原厂 Android 13 的已知指纹如下。任何不同 SKU、容量、分区名和固件版本都须重新校验，不可将 W202DS/W205DS 等视为相同设备。

```
ZTE/CN_P720P01/P720P01:13/TP1A.220624.014/20250312.233040:user/release-keys
```

Windows 安装 [Platform-Tools](https://developer.android.com/tools/releases/platform-tools)，使用正常数据线；设置 → 关于平板 → 连击版本号七次，开启 USB 调试、在平板端确认电脑的 RSA 指纹。使用 `scripts/inspect-device.ps1`（只读）或：
```powershell
adb devices
adb shell getprop ro.product.model
adb shell getprop ro.build.fingerprint
adb shell getprop ro.boot.slot_suffix
adb shell getprop ro.boot.flash.locked
adb shell getprop ro.boot.vbmeta.device_state
adb shell getprop ro.boot.verifiedbootstate
adb shell getenforce
```
仅连接目标设备。不要把完整 adb/fastboot 输出上传论坛，可能暴露序列号。

## 2. 原厂备份先行

在更改 Bootloader 或任何分区前，保留同一机原厂固件的独立副本。优先用厂商支持或已验证的只读通道。参考 [03 Windows AutoD](03-rescue.md)，但不要为了进入 AutoD 故意制造砖机；正常设备上优先使用可靠合法备份渠道。完整分区表、boot_a、vendor_boot_a、dtbo_a、init_boot_a（若存在）、所有 vbmeta A 分区与 super 必须保存并校验；B 槽也按实际分区表记录。NV、persist、校准及个人资料只保留机主自己的离线副本，绝不交换。

逐份计算 SHA-256：
```powershell
Get-FileHash -Algorithm SHA256 .\stock\super.bin
Get-FileHash -Algorithm SHA256 .\stock\boot_a.bin
```
存两份备份，记录文件长度、原厂指纹、槽位与备份日期。无完整原厂备份、恢复通道不清楚、出现读回错误时停止项目。

## 3. Bootloader 解锁

2026 年 10 月原机已实现解锁；12 月恢复原厂后读到 flash.locked=0、vbmeta.device_state=unlocked、verifiedbootstate=orange；这说明解锁真实存在，但现有公开整理记录不足以逐条确认当时的具体解锁命令/令牌流程。**因此不宣称以下 Android 标准命令已在所有 W203DS 上验证。** 若原机已经解锁，不重复解锁。

先在设置打开 OEM 解锁（如果厂商提供），备份所有个人数据。根据 [AOSP 解锁文档](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking) 的标准接口，进入 bootloader 后只读核对：
```powershell
adb reboot bootloader
fastboot devices
fastboot flashing get_unlock_ability
fastboot getvar unlocked
```
仅当设备厂商实现该标准解锁接口、返回允许、已确认型号与备份，并接受清除数据时才执行 `fastboot flashing unlock`，在设备端核对提示并确认；无响应、不支持、返回 0 或出现未知厂商协议时停止，不试网上的随机 OEM/FDL/其他型号解锁命令。此项目不提供跨设备绕过、第三方密钥或未经核验的解锁镜像。

解锁后正常启动，确认 ADB 重新授权，重复上述属性读取，证实 unlocked/orange。**永远不要在定制 ROM、Magisk 或非原厂 AVB 子链上重锁。**

## 4. 建议建立自己的验收记录

记录解锁前后属性、备份完整性、工具版本、每次操作时间和结果；在公开 Issue 中删除序列号、IMEI、网络地址和日志中的账户/凭据。

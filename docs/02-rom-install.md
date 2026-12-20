# 02｜RC2.5 ROM 架构、重建与永久安装

先完成 [01](01-unlock-backup.md)，并读 [03](03-rescue.md)。下文给出原机成功路线与重建契约，不是未经核验的一键包。

## 1. 设计：只改必要部分

原机使用 Android 13 AOSP，产品树为 `device/zte/p720p01` 与 `device/zte/p720p01_v2`，构建产品 `p720p01_a13_v2-user`。保持当前已解锁的 SPL/U-Boot 启动环境（不恢复、重写或重新锁定）、原厂内核、vendor_boot、dtbo、校准数据及原厂 vendor/odm/vendor_dlkm。参考 [动态分区](https://source.android.com/docs/core/ota/dynamic_partitions/implement)、[fastbootd](https://source.android.com/docs/core/architecture/bootloader/fastbootd) 和 [AVB](https://android.googlesource.com/platform/external/avb/)。

RC1 的重建与安全兼容不完整导致启动循环。RC2.5 选择了最小变更路线：保持原厂顶层 vbmeta_a、boot_a（安装阶段无 Magisk）、vbmeta_vendor_a、vbmeta_odm_a、vbmeta_system_ext_a；构建新的 system_a、system_ext_a、product_a 与相应校验链；仅写入以下三项：

| 物理写入目标 | 文件 |
|---|---|
| super | super.sparse.img |
| vbmeta_system_a | vbmeta_system.img |
| vbmeta_product_a | vbmeta_product.img |

原厂 super 为 6,677,331,968 bytes；历史动态分区组上限 6,673,137,664，metadata size 65536，metadata slots 3。原机活跃 A 组；B 逻辑分区大小为零。这不等同十月解锁载体只能写 A：十月底层载体与十二月 ROM 动态分区安装是不同工作。**不重分区、不改 GPT、不要切换 B 槽试运气。** 这些数值仅适用于已核实同版分区表。AVB flags=0 保持 dm-verity；解锁状态仍为 orange，不等同原厂锁定安全等级。

## 2. 自备输入与构建

在 Linux/WSL2 适用环境中准备 AOSP Android 13 源码（参考 [AOSP 构建](https://source.android.com/docs/setup/start)）、相应 JDK、足够磁盘空间（本项目历史工作区约数百 GB）、与你设备完全匹配的原厂备份及提取的 vendor/odm、AVB 信息、必要的合法 Google 组件（可选）。可公开文件和输入契约见 [build/README.md](../build/README.md)。不得使用别人的 NV、校准数据或私钥。

原始目标环境使用 `p720p01_a13_v2`、`user`、AOSP JDK11、`out-p720p01-v29-user-policy`；已生成的 AOSP 系统输出与原厂对应分区结合，由 AVB、lpmake 等工具重建 super / 子 vbmeta；构建后进行 lpdump/lpunpack、AVB 验证、SELinux 编译、checkvintf 和 priv-app 权限审计。原机 RC2.5 的构建门禁已通过，priv-app 有 WallpaperCropper 和 OneTimeInitializer 警告需留意。

源代码、原厂输入与签名键的完整再现尚未在干净工作区验证；自行生成密钥不会产生原机完全相同哈希，也未证明可在其他设备上被该厂商链接受。公开支持依据是原机实录，不是每台机器自动可安装的保证。

## 3. 只读预检

有完整可信 ROM 文件和备份时：
```powershell
python scripts/verify-rom.py --dir PATH_TO_RC25_IMAGES
adb shell getprop ro.boot.slot_suffix
adb shell getprop ro.boot.flash.locked
adb reboot bootloader
fastboot devices
fastboot getvar current-slot
fastboot getvar partition-size:super
fastboot getvar unlocked
```

原机 RC2.5 参考摘要见 [manifest](../release/rc2.5-manifest.json)。自己的重建结果另立清单并校验，不得因哈希不同跳过 AVB/分区验证。避免连接多台设备、USB 集线器或低电量。

## 4. 刷入历史路线（手工确认）

**只适用于已核对的 W203DS 原厂基线、解锁 A 槽、自己已验证的目标镜像和可回滚备份。** 未达到任何先决条件，不执行写入。确认当前 bootloader 支持写入物理 super 及两个 vbmeta；若当前协议或分区名不同，停止并检查，不自动进入其他模式或强刷。以下为历史安装写入范围的示例，镜像须是经校验的实际文件：

```powershell
fastboot flash super PATH_TO_SUPER_SPARSE_IMG
# 只有全部分块 OKAY 才继续；错误时不要重启或跳过。
fastboot flash vbmeta_system_a PATH_TO_VBMETA_SYSTEM_IMG
fastboot flash vbmeta_product_a PATH_TO_VBMETA_PRODUCT_IMG
# 确认三项均成功、槽位仍 A、没有其他错误才 reboot。
fastboot reboot
```

不使用 --disable-verity/--disable-verification，不刷原厂顶层 vbmeta 和 boot，不执行 erase super、设置活动 B 槽、全盘格式化或重锁。fastboot 返回 OKAY 只能说明写入传输完成，不能保证系统启动。启动失败时保存日志，采用 [03 救砖](03-rescue.md)。

## 5. 启动验收与可选增强

```powershell
adb wait-for-device
adb shell getprop sys.boot_completed
adb shell getprop ro.build.version.release
adb shell getprop ro.build.display.id
adb shell getprop ro.boot.slot_suffix
adb shell getprop ro.boot.verifiedbootstate
adb shell getprop ro.gsid.image_running
adb shell getenforce
```

确认 boot_completed=1、Android 13、A 槽、SELinux Enforcing，并排除正在运行 DSU/GSI。进行 [日用验收](04-pitfalls-acceptance.md)。Root 是可选后装步骤，不是永久安装条件；若使用 Magisk，只使用[官方文档](https://topjohnwu.github.io/Magisk/install.html) 对机主自己匹配的引导镜像处理，保留未修改的原始镜像及独立恢复路径。不要照搬其他机器的 patched boot。

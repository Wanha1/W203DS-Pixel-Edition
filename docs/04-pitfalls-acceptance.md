# 04｜踩坑、日用修复和验收

## 开发时间线
| 时间 | 实际发现或结论 |
|---|---|
| 2026-10-27~31 | 10-27 首次临时解锁后恢复 stock SPL/U-Boot 又回锁；改用 W203DS 专用持久 carrier 并确认 A/B 读回与 unlocked/orange，原厂备份；Android 15 GSI/DSU 启动卡 Logo；曾见 HASH_MISMATCH，恢复原厂 super 并验证分区，原厂 Root/Google Play 路线成功。解锁过程的历史证据已补充；完整命令与可复用 carrier 构建仍未核实。 |
| 2026-12-12~15 | Android 13 DSU V3.1 首次到桌面但触控对角反向，V3.3 修横屏仍有竖屏/触摸板问题，V3.5 完成四向旋转和主要硬件验收；Pixel Tablet 风格适配继续。 |
| 2026-12-16 | RC1 永久刷入后启动循环、Recovery 清除数据无效；不要把 AVB OK 当作内核成功启动。子链、内核预期和安全兼容综合复核，不能把单个属性缺失臆断为唯一根因。 |
| 2026-12-16~17 | Windows 内置 AutoD 端口重枚举救砖，七项逐项全量回读匹配并恢复原厂。 |
| 2026-12-17 | RC2.5 保留原厂 boot/底层与顶级校验，合成系统分区并永久安装成功。 |
| 2026-12-19~20 | 扩展日用配置，开发者模式与四向旋转问题实机定位；机主确认整体达到日用满意状态。 |

## 旋转：不是每个 APP 都会服从传感器

QQ 可四向旋转，但微信、企业微信、红果免费漫剧等请求固定方向。先打开系统自动旋转。Android 13 WindowManager 支持忽略 APP 的固定方向请求。使用已授权 ADB：
```powershell
adb shell wm get-ignore-orientation-request -d 0
adb shell wm set-ignore-orientation-request -d 0 true
adb shell wm user-rotation -d 0 free
adb shell settings put system accelerometer_rotation 1
```
用 [rotation-compat.ps1](../scripts/rotation-compat.ps1) 或上述命令，可全局生效，不依赖每个应用单独 Hook。曾验证微信、企业微信、红果漫剧在人工控制四个 display 方向时保持前台；未证明所有第三方界面都无裁切，传感器真实旋转和重启持久性需复验。部分相机/视频/游戏可能依赖原方向，若异常回滚：
```powershell
adb shell wm set-ignore-orientation-request -d 0 false
adb shell wm user-rotation -d 0 free
```
实际脚本默认只读，须明确 Apply 才改设置。

## 开发者模式失踪

原机曾出现 developer_settings=1、adb_enabled=1，但设置菜单隐藏；原因之一为系统活动监控留下 mControllerIsAMonkey=true（AOSP Settings 会排除 Monkey 状态）。并非所有隐藏都同因；确认没有 Device Owner/企业限制、没有正在进行的自动化时：
```powershell
adb shell settings get global development_settings_enabled
adb shell settings get global adb_enabled
adb shell dumpsys activity | Select-String mControllerIsAMonkey
adb shell 'echo q | am monitor'
adb shell am start -W -a android.settings.APPLICATION_DEVELOPMENT_SETTINGS
```
如组件被禁用且机主已经有可用 Root，可针对该组件 `pm enable --user 0`，而不是清空 Settings 数据或删除权限。见 [repair-developer-options.ps1](../scripts/repair-developer-options.ps1)。不要用 monkey 启动 APP；改用 `am start`。不绕过组织管理策略。

## 充电和续航

机主报告电脑 USB 供电时边使用边掉电，多个充电器曾显示需四小时以上。原厂历史也可能存在；没有充分协议/功率数据，不能断言是 ROM、电池或某充电头的必然问题。USB-A/C、线材、充电器多口功率分配、负载与温度都会影响净充电。使用已知兼容供电与数据线、USB 电力计，在相同电量与亮度、空闲/负载条件下记录电压电流，再定位协议和耗电。不要篡改电池温度、安全电流限值或电量统计来伪造快充。

## 验收表

| 项目 | 原机状态 |
|---|---|
| Android 13 启动、A 槽、Root 后 SELinux Enforcing | 已验证 |
| V3.5 四边触控、磁吸键盘、触摸板双指滚动、鼠标、四向旋转 | 历史实机通过；最终版应再次验证 |
| V3.5 前后相机、音频、Wi-Fi、蓝牙、USB、锁屏唤醒 | 历史实机通过；最终版应再次验证 |
| 微信/企业微信/红果漫剧人工四向旋转 | 已实机验证 |
| 开发者选项入口 | 已修复；重启后应再验证 |
| 原厂完整救砖回读 | 已验证 |
| 充电协议及长时续航 | 未完整定量验证 |
| 最终版断线冷启动、所有 APP 兼容、其他 W203DS | 未独立全面验证 |

机主日用满意是一个重要里程碑，不代表上述未完成的独立验证自动通过。欢迎其他机主提交隐私脱敏的测试记录。

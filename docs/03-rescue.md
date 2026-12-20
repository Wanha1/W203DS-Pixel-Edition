# 03｜Windows 救砖：W203DS 实测 AutoD

## 事故与边界

2026-12-16 RC1 写入 super、子 AVB 后，设备在 Logo/黑屏/充电界面间重启。清除数据及缓存无效，连接仅闪现数秒。12-16 至 17 成功通过内置下载模式恢复原厂 A 槽；七项完整回读 SHA-256 均匹配，实机启动原厂 Android 13（解锁仍保留）。这不是任意展锐机通用流程。

## 工具及准备

Windows、直连 USB 数据线、已核实的 [Zadig](https://zadig.akeo.ie/)、[spreadtrum_flash](https://github.com/TomKing062/spreadtrum_flash)（历史参考提交 [a9cf5e8](https://github.com/TomKing062/spreadtrum_flash/tree/a9cf5e8754c26e4b36887f05b8f6fbf827cfd31f)）、与本机完全匹配并校验过的原厂备份，充足磁盘空间。仅为现场确认的 Sprd Gadget Serial、USB VID:PID 1782:4D00 更换 libusbK 驱动；不要改键鼠、ADB 或 fastboot 驱动。先启动监听再连接，切勿频繁人工重启浪费窗口。

已知历史工具 SHA-256：spd_dump.exe 8a5f06a40ade6c30c3b12abb4a7484d13c500b206cda601e574803b100b60725；libusb 0d07ff62b5490157e52e67d2f08b45ef0a86783795fe06f5166ec7292e38908c。自行编译后的哈希会不同，应核对来源和功能；工具不在此重新分发。

## 1. 捕获正确的两阶段 USB

同一 VID:PID 出现两次，不代表同一状态。完整历史实录：
- 初始 Full Speed，端点最大包长 64，接口 0、OUT 0x01、IN 0x81。设备描述符 `12010002ff0000408217004d302401020001`；配置描述符 `09022000010103c0010904000002ff0000000705810240000007050102400000`。
- 工具监听唯一确认的本机，申请接口 0，control transfer (0x21,0x22,0x0601,0)，无 payload；仅一次发送 mode 2 请求 `7e000000000800fe827e`，要求收到完全相同 10 bytes；释放接口、关闭句柄。
- 观察旧端口消失（历史最多等 2.5 秒）和新端口出现（历史最多等 8 秒），High Speed、512 bytes，配置描述符 `09022000010103c0010904000002ff0000000705810200020007050102000200`，版本应答 SPRD4:AutoD。
- 正式接管阶段立即使用同一工具进程；不要重复 mode 2、不要上传别的机型 FDL。内置下载模式成功路径未上传外部 FDL 二进制。
- 确认身份、版本和分区表，读不出 GPT、描述符不同、版本为 FFFF/SPRD3、没有回显或重枚举时，停止。历史临时程序流程见上；本仓库不将其伪称为通用自动接管工具。

```powershell
spd_dump.exe --wait 4 partition_list table.xml
```
在新的独立工作目录，进入稳定 FDL2 提示符，再使用 `blk_size 0xf800`；期间保持同一会话。初始提示或设备管理器在线不等于读写稳定。初次 read-only 会话曾成功，但复用旧连接时出现 LIBUSB_ERROR_TIMEOUT；重新等待新的全速窗口才再次成功。

## 2. 全量备份与写前核对（只读）

在确认正确 FDL2 会话后逐条操作，文件名每轮不同：
```text
read_part misc 0 4096 state.bin
read_part uboot_log 0 16777216 uboot_log.bin
read_part boot_a 0 67108864 current-boot_a.bin
read_part vbmeta_a 0 1048576 current-vbmeta_a.bin
read_part super 0 1048576 super-header.bin
read_part super 5368709120 1048576 high-offset.bin
read_part super 0 6677331968 backup-super.bin
read_part misc 0 4096 prewrite-state.bin
```
以上长度取自本机，须先核对分区表。额外保存 pgpt/分区 XML，以及所有 vbmeta A、vendor_boot_a、dtbo_a、init_boot_a（如存在）。比较 misc、分区容量/起止、校验结果、原厂版本；确保没有在途 OTA/快照合并。高偏移抽样全零不能独自证明寻址正确，仍须完整回读。

## 3. 原机实际恢复范围

仅当确认差异项、来源、回滚条件后，才允许逐项写入。下表只描述历史 A 槽事故，不是未来固定写入清单：

| 分区 | 完整 bytes |
|---|---:|
| boot_a | 67108864 |
| vbmeta_a | 1048576 |
| vbmeta_system_a | 1048576 |
| vbmeta_product_a | 1048576 |
| vbmeta_vendor_a | 1048576 |
| vbmeta_odm_a | 1048576 |
| super | 6677331968 |

每项执行 `write_part <分区> <本机原厂备份文件绝对路径>` 后，确认写入字节数，再执行 `read_part <分区> 0 <完整字节数> <新回读文件>`。用 Windows `Get-FileHash -Algorithm SHA256` 比较原厂文件与回读文件，必须完全一致才进行下一项。历史 vendor_boot_a、dtbo_a、init_boot_a 与 vbmeta_system_ext_a 相同，未写。原厂 super 的历史 SHA-256：f3ced2c432734649ee0bde970683efbd28da56fccb4f764da2ccc7d4f0f8490c；boot_a：ece92a3a41d665158ae7319e2900cde0f05fda968290b5f2882603055cf53d9a。自己的匹配固件可能不同，不可凭哈希从网上找来替代。

绝不写 GPT、SPL、U-Boot、NV、persist、校准、misc 或 userdata；不通过重分区来消除 FDL2 incompatible partition。任何写入错误停止后续，保留日志及部分写入状态，勿在传输中拔线。仅在全部完整回读及 misc 前 4096 bytes 不变后，同一会话普通 `reset`。

## 4. 救砖验收

实机成功证据：正常启动、原厂 fingerprint、sys.boot_completed=1、_a、normal、orange、unlocked、SELinux Enforcing。记录完整读回一致不代表硬件已验收，随后单独测试触控、显示、网络、相机、休眠和充电。不要为了橙色提示重锁设备。

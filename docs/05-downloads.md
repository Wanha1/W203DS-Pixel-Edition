# 05｜工具和下载入口

本页优先链接上游、不重新上传第三方二进制。遇到失效链接，从相同官方项目主页核对来源和版本，不用来历不明的网盘工具。

| 工具 | 下载 / 文档 | 用途 |
|---|---|---|
| Android SDK Platform-Tools | [官方 Windows/macOS/Linux 下载](https://developer.android.com/tools/releases/platform-tools) | adb、fastboot |
| Zadig | [官方网站](https://zadig.akeo.ie/) | Windows 指定展锐 USB 端口的 libusbK 驱动 |
| spreadtrum_flash | [TomKing062 分支](https://github.com/TomKing062/spreadtrum_flash) · [参考源码提交](https://github.com/TomKing062/spreadtrum_flash/tree/a9cf5e8754c26e4b36887f05b8f6fbf827cfd31f) · [上游](https://github.com/ilyakurdyukov/spreadtrum_flash) | AutoD / FDL 分区操作 |
| AOSP | [源码与构建](https://source.android.com/docs/setup/start) | Android 13 源码 |
| AVB | [AOSP avbtool 源码](https://android.googlesource.com/platform/external/avb/) | 生成与验证子校验镜像 |
| 动态分区 | [AOSP 文档](https://source.android.com/docs/core/ota/dynamic_partitions/implement) | lpmake、lpdump、lpunpack |
| W2xxDS 社区内核 | [dammu/zte-w2xxds-mods-kernel](https://github.com/dammu/zte-w2xxds-mods-kernel) | 展锐设备研究参考，不代表本 ROM 应替换原厂内核 |
| Magisk | [官方 Releases](https://github.com/topjohnwu/Magisk/releases) · [安装说明](https://topjohnwu.github.io/Magisk/install.html) | 可选机主自有 Root |
| LSPosed | [上游 Releases](https://github.com/LSPosed/LSPosed/releases) | 可选模块非必需；核对维护状态和兼容性 |
| MindTheGapps A13 arm64 | [发布页](https://github.com/MindTheGapps/13.0.0-arm64/releases) | 历史使用 20231025_200931，用户自行取得 |
| NikGapps | [官网](https://nikgapps.com/) | 选装组件，用户自行取得 |

项目 ROM 镜像历史标识与校验：[RC2.5 manifest](../release/rc2.5-manifest.json)。发布页提供本项目可公开的重建套件；原厂中兴完整包应由机主合法取得或从自己设备备份，任何设备独有分区、签名私钥和商业应用均不提供下载。原厂文件不可从不明第三方替换。

## 安全提醒

每次下载核对上游链接、签名/哈希及适用版本；在 Windows 仅对已确认的端口换驱动。不要禁用系统安全防护以运行未知程序，不打开公共 ADB 端口。无线调试只在可信局域网通过 Android 配对授权，完成后关闭；不将 ADB 端口暴露在公网（包含公共隧道）。

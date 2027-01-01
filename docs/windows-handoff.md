# 在 Windows 上接手小米 13 Pro 适配

[Smartisan OS Reborn](../README.md) 当前处于源码研究阶段。目标设备是小米 13 Pro（`nuwa`），基线为 Android 16 / LineageOS 23.2。已完成的工作可从[首批检查工具和清单](https://github.com/cybershenyi/SmartisanOS-Reborn/commit/214060cc4b28a8e5b8791e24d6638a37c3d055d7) 复核。还没有完成整机编译、刷写或真机测试。

## 接手后先检查环境

首次交接只查看环境、记录空间和内存情况，保持开发暂停。以下 PowerShell 命令不会启动源码同步或编译。

```powershell
Get-CimInstance Win32_ComputerSystem | Select-Object SystemType, TotalPhysicalMemory
Get-Disk | Select-Object Number, FriendlyName, BusType, Size
Get-Partition | Select-Object DiskNumber, DriveLetter, Size
Get-Volume | Select-Object DriveLetter, FileSystem, SizeRemaining, Size
Get-Command wsl.exe -ErrorAction SilentlyContinue
```

如果已经安装 WSL，可用 `wsl.exe --status` 和 `wsl.exe --list --verbose` 查看状态。先确认哪块是机械硬盘、哪个盘符有足够空间、Linux 虚拟磁盘实际位于哪里。无需格式化磁盘，也不要迁移现有发行版。

[AOSP 官方参考环境](https://source.android.com/docs/setup/start/requirements) 为 x86-64 Linux，至少 400 GB 可用空间和 64 GB 内存。400 GB 估算包括约 250 GB 源码及 150 GB 构建输出。具体机型、缓存和并存的版本会改变用量。查看文档和研究清单无需预留这部分空间。

如使用 WSL 2，建议把专用 Linux 发行版的虚拟磁盘放在选定的大容量硬盘上，源码和输出放进 Linux 的 ext4 文件系统。分别核对宿主盘实际可用空间和 Linux 侧空间。机械硬盘的随机读写可能拖慢同步和编译。此项目尚未实测 WSL 2 全量构建。参考微软的 [WSL 文件系统建议](https://learn.microsoft.com/zh-cn/windows/wsl/filesystems)、[虚拟磁盘说明](https://learn.microsoft.com/zh-cn/windows/wsl/disk-space)和[命令说明](https://learn.microsoft.com/zh-cn/windows/wsl/basic-commands)。

## 恢复开发后的顺序

1. 用 [sources.json](../sources.json) 和 [README](../README.md) 复核 20 个研究仓库、6 个设备相关提交及上游布局测试。硬件库、内核、内核设备树和模块目前仅固定版本。已有 8 组桌面几何测试通过，未验证真机画面。
2. 先验证 LineageOS 原版和 [nuwa 设备清单](../manifests/nuwa.xml)。确认机型、地区、固件要求与两棵设备树所需的专有文件。提取来源版本不能单独作为刷写依据。
3. 基线硬件验证通过后再合并桌面与「一步」。保留系统修复和 SELinux 强制执行，核对侧栏服务、正式签名和额外特权应用。实验清单仅供源码对照。
4. 后续可独立评估 TNT 风格的 Mac 客户端。先用 [scrcpy](https://github.com/Genymobile/scrcpy) 测试 USB 数据或局域网传输、虚拟显示和键鼠输入，再验证手机端独立桌面、多窗口、输入焦点及断连恢复。上游手机桌面会在多显示器场景回退，不能直接当作外接桌面。将手机端显示会话、视频流和输入协议与 macOS 界面分开设计。此项尚未开发，不能据此认为原厂 TNT 已能运行。

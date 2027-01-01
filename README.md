# Smartisan OS Reborn · 重生

在小米 13 Pro（`nuwa`）上重建 Smartisan OS 的桌面和「一步」交互。底层采用 Android 16 / LineageOS 23.2，交互层参考 [OpenSmartisanOS](https://github.com/OpenSmartisanOS/android/tree/9dc3f5b4e9071be6e50649d7ec65e21d31850af0)。

**当前处于源码研究阶段。** 仓库提供源码清单和可复现的检查工具。尚未完成整机编译和真机验证，没有可刷入的镜像。

## 目前能确认什么

| 方向 | 已确认 | 还需要验证或开发 |
| --- | --- | --- |
| 硬件 | 有 [nuwa 设备树](https://github.com/LineageOS/android_device_xiaomi_nuwa/tree/5b6d498f9303c952b6e2fd655ee42a1a95d86b9e) 和 [SM8550 公共设备树](https://github.com/LineageOS/android_device_xiaomi_sm8550-common/tree/dfb9e56a0d9c38742ec569471d25657f91a4a38b)，已固定六个设备相关仓库的提交 | 准备匹配的专有文件，验证基线启动、通话、相机、指纹、充电和待机 |
| 桌面 | 上游 [布局选择器](https://github.com/OpenSmartisanOS/android_packages_apps_Launcher3/blob/9222aa7dc53edcd84e7d7d1f5ff65706f622bf1b/src/com/android/launcher3/smartisan/config/SmartisanLayoutSelector.kt#L36-L70) 支持 3×4、4×5。[启动逻辑](https://github.com/OpenSmartisanOS/android_packages_apps_Launcher3/blob/9222aa7dc53edcd84e7d7d1f5ff65706f622bf1b/src/com/android/launcher3/LauncherApplication.java#L40-L66) 强制使用 4×5 | 真机渲染、触控、手势、挖孔避让，经典 3×3 九宫格需另做 |
| 一步 | [系统服务](https://github.com/OpenSmartisanOS/android_frameworks_base/blob/c482886ddb0283ba9e7be9e342eab5c7d8360f40/services/core/java/com/android/server/wm/SidebarManagerService.java)、SystemUI、[Sidebar](https://github.com/OpenSmartisanOS/android_packages_apps_Sidebar/tree/81b0949119c2431e99b744613c9436ac2b7a8185)、桌面和设置中已有实现 | 验证正式签名、SELinux 强制执行、左右侧栏和跨应用拖放 |
| 闪念胶囊、大爆炸、TNT | 找到部分接口或素材，独立的 [IdeaPills](https://github.com/OpenSmartisanOS/android_packages_apps_IdeaPills/tree/46c270913a03b46bd7c4f592bcf7fa10c2865ea2) 仓库仅有说明和许可证 | 未确认完整可用的实现，暂不列入首版 |

## 如何复核

需要 Git、Python 3.9+。布局测试另需 Bash、JDK 和 Kotlin/JVM 编译器，已用 JDK 25、Kotlin 2.3.20 运行。以下命令在仓库根目录执行，无需连接手机。

```bash
# 首次运行可按提交下载缺少的研究仓库。已有目录不会被覆盖。
python3 checks/verify.py --fetch ./upstream

# 复核已有源码时省略 --fetch。
python3 checks/verify.py ./upstream
bash checks/layout/run.sh ./upstream/OpenSmartisanOS/android_packages_apps_Launcher3
```

- [来源索引](sources.json) 记录 24 个提交。检查脚本读取 15 个 OpenSmartisanOS 仓库和 5 个 LineageOS 仓库。另 4 个硬件和内核仓库只记录版本。完整 Android 源码树仍有其他依赖。
- [静态检查](checks/verify.py) 核对提交、设备依赖、实验清单、侧栏服务声明和 169 份上游资源的 SHA-256。nuwa 的 33 个框架资源名和 8 个 SystemUI 资源名、LineageOS 桌面覆盖包的 1 个资源名均能在对应的 ID 表中找到。资源名匹配仍需通过实际构建和运行时覆盖验证。
- [桌面测试](checks/layout/CheckNuwa.kt) 直接编译上游四个 Kotlin 布局文件，用简化的 JVM 几何类型和上游 XML 检查格子与底栏。在 [1440×3200](https://www.mi.com/global/product/xiaomi-13-pro/specs/)、[560 dpi](https://github.com/LineageOS/android_device_xiaomi_nuwa/blob/5b6d498f9303c952b6e2fd655ee42a1a95d86b9e/BoardConfig.mk#L13) 下，两种网格和四组模拟边距共 8 组均无越界或重叠。另验证了 3×3、5×5、多显示器和最小宽度 600 dp 的回退行为。测试不运行 Android 界面。

## 适配顺序

1. 用 [nuwa.xml](manifests/nuwa.xml) 对照 LineageOS 23.2 的设备依赖。先验证未经交互层修改的基线，保留可对照的硬件测试结果。
2. 单独移植桌面。保留新基线里的系统修复，逐项合并交互改动。
3. 接入「一步」。[onestep.xml](manifests/experimental/onestep.xml) 仅用于对照源码，会整仓替换框架、桌面、设置和系统策略并加入 Sidebar。它基于 LineageOS 默认清单，不能叠加在 OpenSmartisanOS 默认清单上，也不应直接用于发布构建。

Android 的 `repo` 解析器已能解析上述清单组合。以下三个问题要在整机集成前处理。

- [上游默认清单](https://github.com/OpenSmartisanOS/android/blob/9dc3f5b4e9071be6e50649d7ec65e21d31850af0/default.xml#L938) 仍选用 LineageOS 的系统策略。实验清单选用了带 [sidebar 服务标签](https://github.com/OpenSmartisanOS/android_system_sepolicy/blob/2c81d4cb46f0d5ba9bd9996d619fcce7a02a5550/private/service_contexts#L452) 的版本，仍需在强制执行模式下验证。
- [桌面身份检查](https://github.com/OpenSmartisanOS/android_frameworks_base/blob/c482886ddb0283ba9e7be9e342eab5c7d8360f40/services/core/java/com/android/server/wm/SidebarManagerService.java#L721-L728) 固定了安装路径和测试证书指纹。发布构建需要绑定实际签名并验证授权。
- 上游 [SystemUI 构建规则](https://github.com/OpenSmartisanOS/android_frameworks_base/blob/c482886ddb0283ba9e7be9e342eab5c7d8360f40/packages/SystemUI/Android.bp#L1167-L1172) 同时依赖模拟来电应用 SosFakeCall。其[默认权限文件](https://github.com/OpenSmartisanOS/android_frameworks_base/blob/c482886ddb0283ba9e7be9e342eab5c7d8360f40/packages/SosFakeCall/default-permissions/default-permissions-org.opensmartisanos.fakecall.xml#L3-L5) 声明了固定的通知和读取电话状态权限。该应用不在本项目首版计划中。

## 许可

这是独立社区项目，与锤子科技、小米、LineageOS 和 OpenSmartisanOS 无官方隶属关系。本项目原创代码采用 [Apache License 2.0](LICENSE)。第三方代码、商标与素材受各自许可及权利约束。本仓库不分发厂商固件、专有驱动、原厂资源包或签名密钥。

# Smartisan OS Reborn · 重生

在小米 13 Pro（`nuwa`）上重建 Smartisan OS 的桌面和「一步」交互。

**当前阶段为源码研究。** 还没有完成整机编译和真机验证，暂无可刷入的系统镜像。请勿把本仓库的文件写入手机分区。

## 第一台设备

| 项目 | 目标 |
| --- | --- |
| 设备 | Xiaomi 13 Pro · nuwa |
| 系统基线 | Android 16 · LineageOS 23.2 |
| 硬件支持 | [nuwa 设备树](https://github.com/LineageOS/android_device_xiaomi_nuwa/tree/lineage-23.2) 与 [SM8550 公共设备树](https://github.com/LineageOS/android_device_xiaomi_sm8550-common/tree/lineage-23.2) |
| 交互参考 | [OpenSmartisanOS](https://github.com/OpenSmartisanOS/android/tree/lineage-23.2) |

## 验证顺序

1. 验证原始 LineageOS 能在 nuwa 上启动，检查通话、相机、指纹、充电与待机。
2. 接入桌面、系统框架、设置和侧栏，保持 SELinux 强制执行，验证跨应用拖放。
3. 逐项评估大爆炸、闪念胶囊与其他服务，分别记录实测结果。

## 项目边界

本项目由社区独立发起，与锤子科技、小米、LineageOS 和 OpenSmartisanOS 无官方隶属关系。项目原创代码采用 [Apache License 2.0](LICENSE)。引用的第三方代码、商标与素材受各自许可及权利约束。仓库不分发厂商固件、专有驱动、原厂资源包或签名密钥。

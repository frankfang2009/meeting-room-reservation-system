# 会议室预约系统

[English](README.en.md) · [贡献指南](CONTRIBUTING.md) · [安全策略](.github/SECURITY.md) · [Apache-2.0](LICENSE)

[![CI](https://github.com/frankfang2009/meeting-room-reservation-system/actions/workflows/ci.yml/badge.svg)](https://github.com/frankfang2009/meeting-room-reservation-system/actions/workflows/ci.yml) [![CodeQL](https://github.com/frankfang2009/meeting-room-reservation-system/actions/workflows/codeql.yml/badge.svg)](https://github.com/frankfang2009/meeting-room-reservation-system/actions/workflows/codeql.yml)

一个面向可信局域网、可自托管的会议室/笔录室预约系统。V2.5.2 源码使用 React、Flask 与 SQLite，提供共享日历、预约管理、数据中心与办件明细 CSV、公开大屏、用户与房间管理、备份恢复、离线帮助中心、Windows 全新安装与离线累计升级链，以及可直接下载的 macOS 自托管版。

**[下载 V2.5.2 macOS 版（DMG）](https://github.com/frankfang2009/meeting-room-reservation-system/releases/download/v2.5.2/meeting-room-v2-2.5.2-macOS-arm64.dmg)** · [发布说明、ZIP 和 SHA-256](https://github.com/frankfang2009/meeting-room-reservation-system/releases/tag/v2.5.2)

适用于 macOS 13 及以上的 Apple Silicon Mac。应用尚未签名或公证，请先核对摘要，再按下方说明启动。

> Windows 版当前公开的是源代码，不是正式 Windows 安装包。安装包与累计升级包仅供内部测试，
> 尚未完成普通用户实机验收和 Authenticode 签名。仅支持 Windows 10/11 64 位 x86-64（AMD64），
> 不支持 Windows ARM64 和 32 位系统。

V2.5.2 改进了多用户预约和交接同步，修复翻页与筛选冲突、Mac 服务持续运行时漏备份和登录过期时草稿提示不准的问题。详见[更新记录](v2/CHANGELOG.md)。

## 主要能力

- 全单位共享预约日历；员工只能修改或取消本人预约，管理员可管理全单位预约。
- revision 并发保护、时段冲突检测，以及预约、占用时段和事件的同事务提交。
- 预约记录、网页内提醒、全局/个人标签和手动复制对外提醒文本。
- 公开大屏使用服务端白名单投影和姓名脱敏，不返回案号、备注、标签或工作人员身份。
- 首次设置阶段只绑定回环地址；完成配置并重启后才开放可信局域网监听。
- 安装身份校验、诊断、每日备份与原子恢复；异常数据库默认 fail-closed。

## 安全与部署边界

产品面向受信任的局域网，当前仍使用 HTTP（Windows 版限 Domain/Private 局域网；macOS 自托管版建议本机使用）。不要把服务直接暴露到互联网、访客网络或不受信任的 Wi-Fi；部署方需要自行保证终端、网络、防火墙和操作系统账户安全。生产或客户数据库、日志、备份、密钥和真实个人信息不得提交到仓库或 Issue。

详细要求见 [安全部署说明](v2/docs/SECURITY-DEPLOYMENT.md) 与 [漏洞报告策略](.github/SECURITY.md)。

## macOS 自托管版（下载即用）

使用 Apple Silicon（M 系列）Mac 的用户无需安装 Python 或 Node：

1. 下载 [V2.5.2 DMG](https://github.com/frankfang2009/meeting-room-reservation-system/releases/download/v2.5.2/meeting-room-v2-2.5.2-macOS-arm64.dmg)，核对[发布说明](https://github.com/frankfang2009/meeting-room-reservation-system/releases/tag/v2.5.2)中的 SHA-256。
2. 双击挂载 DMG，把 `会议室预约系统V2-macOS` 文件夹拖到「应用程序」或任意可写位置（不要在 DMG 里直接运行），然后推出 DMG。
3. 首次双击 `启动.command` 时 macOS 会拦截：右键 →「打开」→ 再点「打开」放行（只需一次）。
4. 浏览器自动打开 `http://127.0.0.1:8080`，按向导创建首名管理员、笔录室和工作时间即可使用。
5. 全部数据保存在文件夹内的 `data/`、`backups/`、`logs/`；从 V2.5.2 起，服务持续运行时每天 02:00 检查备份，Mac 睡过该时刻会在唤醒后检查补做；删除文件夹即彻底卸载。有新版本时，管理员会在「系统状态」页看到提示（仅提示，不自动安装）。

已有安装请先看[随包使用说明的第四节](v2/installer/payload_templates_macos/使用说明.txt)。将新版放进单独的可写目录，备份并停止旧版后再复制数据，保留旧目录供核对和回退。支持 macOS 13 及以上、arm64。

## 快速开始（开发环境）

完整本地门禁固定使用 Python 3.13.14、Node.js 22.17.1、npm 和 [uv](https://docs.astral.sh/uv/)；
后端直接依赖固定为 Flask 3.1.3 与 Waitress 3.0.2。生产包自带冻结运行时，普通用户
无需另装 Python 或 Node.js。

```bash
v2/scripts/bootstrap-dev.sh
v2/scripts/check.sh
```

前端开发：

```bash
cd v2/frontend
npm run dev
```

构建前端后，可从 `v2/backend` 运行本地首次设置服务：

```bash
cd v2/frontend && npm run build
cd ../backend && .venv/bin/python server.py
```

新数据库会以 V2 generation 2、`setup_complete=0` 创建，并在首次设置完成前只监听 `127.0.0.1:8080`。请只使用隔离的开发数据；不要把客户数据复制到开发环境。

## 项目结构

- `v2/frontend/`：React/Vite 正式前端。
- `v2/backend/`：Flask API、认证权限、SQLite 数据、备份和运行服务。
- `v2/installer/`：Windows 全新安装、离线累计升级候选工具和 macOS 自托管打包。
- `v2/docs/`：产品、API、架构、安全和发布契约。
- `02_开发工作区/`：V1 历史源码与升级验证材料，仅作兼容维护和审计证据，不接受新功能。

V2 是全新安装代际，永远不读取、迁移、修改或删除 V1 数据。

## 文档

- [V2 概览](v2/README.md)
- [产品契约](v2/docs/PRODUCT-CONTRACT.md)
- [API 契约](v2/docs/API-CONTRACT.md)
- [架构说明](v2/docs/ARCHITECTURE.md)
- [发布门禁](v2/docs/RELEASE-CHECKLIST.md)
- [支持说明](SUPPORT.md)

## 参与贡献

欢迎提交 Issue 和 Pull Request。开始前请阅读 [贡献指南](CONTRIBUTING.md)；涉及权限、数据边界、公开大屏或安装/恢复流程的修改，应同时更新契约文档并补回归测试。

本项目采用 [Apache License 2.0](LICENSE)。第三方组件仍适用各自许可证，见 [第三方声明](THIRD_PARTY_NOTICES.md)。
